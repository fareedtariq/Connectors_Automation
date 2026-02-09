import logging
import pandas as pd
import json
import time
from pages.base_page import BasePage
from config.config import ENDPOINTS, POLL_INTERVAL, MAX_POLL_ATTEMPTS

logger = logging.getLogger(__name__)


class PromptPage(BasePage):
    """Prompt operations with validation and combined logs"""

    def __init__(self, session=None):
        super().__init__(session=session)

    def read_prompts_from_csv(self, csv_path):
        try:
            df = pd.read_csv(csv_path)
            logger.info(f"Loaded {len(df)} prompts from CSV")
            return df.to_dict("records")
        except Exception as e:
            logger.error(f"CSV read failed: {e}")
            return []

    def send_prompt(self, prompt_text, connector_id=None):
        payload = {
            "content": prompt_text,
            "model_type": "chat"
        }
        if connector_id:
            payload["connector_id"] = connector_id

        response = self.post(ENDPOINTS["chat_prompts"], data=payload)

        if response.status_code in (200, 201):
            return response.json().get("data", {}).get("id")

        logger.error(f"Prompt send failed: {response.status_code}")
        return None

    def poll_chat_until_complete(self, chat_id):
        url = f"{ENDPOINTS['chats']}/{chat_id}"

        for _ in range(MAX_POLL_ATTEMPTS):
            time.sleep(POLL_INTERVAL)
            response = self.get(url)

            if response.status_code != 200:
                continue

            data = response.json().get("data", {})
            if data.get("status") == "completed":
                return response.json()

        return None

    def validate_command_execution(self, logs_data, expected_cmd):
        """Validate command execution, safely handling string or dict logs"""
        for log_entry in logs_data:
            # If the log entry is a dict, try to get nested result safely
            if isinstance(log_entry, dict):
                log_content = log_entry.get("log", {})
                if isinstance(log_content, dict):
                    result = str(log_content.get("result", ""))
                else:
                    result = str(log_content)  # in case log_content is a string
            else:
                # fallback if log_entry is just a string
                result = str(log_entry)

            # Check if expected command exists in result
            if expected_cmd in result:
                return True
        return False

    def extract_data(self, chat_response, prompt_text, function_name=None):
        if not chat_response:
            return prompt_text, "No reply received", "Error: No response received", False

        data = chat_response.get("data", {})
        conversation = data.get("conversation", [])

        reply_content = None
        combined_logs = []
        logs_data = []

        for msg in conversation:
            reply = msg.get("reply", {})
            if isinstance(reply, dict) and reply.get("content"):
                reply_content = reply["content"]

            msg_logs = msg.get("logs", [])
            logs_data.extend(msg_logs)

            for log in msg_logs:
                if isinstance(log, dict):
                    combined_logs.append(json.dumps(log))
                else:
                    combined_logs.append(str(log))

        command_validated = False
        if function_name:
            expected_cmd = f"barie_mcp_cli tool call {function_name} --server hugging_face_connector"
            command_validated = self.validate_command_execution(logs_data, expected_cmd)

        return (
            prompt_text,
            reply_content or "No reply received",
            "\n".join(combined_logs),
            command_validated
        )

    def execute_prompt(self, prompt_id, prompt_text, function_name=None,
                       test_type=None, connector_id=None):

        chat_id = self.send_prompt(prompt_text, connector_id)
        if not chat_id:
            return {
                "prompt_id": prompt_id,
                "prompt_content": prompt_text,
                "reply_content": None,
                "logs": "Error: Failed to create chat"
            }

        chat_response = self.poll_chat_until_complete(chat_id)

        prompt_content, reply_content, logs, validated = self.extract_data(
            chat_response,
            prompt_text,
            function_name
        )

        return {
            "prompt_id": prompt_id,
            "prompt_content": prompt_content,
            "reply_content": reply_content,
            "logs": logs
        }

    def save_results_to_csv(self, results, output_file):
        df = pd.DataFrame(results)

        required_cols = [
            "prompt_id",
            "prompt_content",
            "reply_content",
            "logs"
        ]

        for col in required_cols:
            if col not in df.columns:
                df[col] = None

        df = df[required_cols]
        df.to_csv(output_file, index=False, encoding="utf-8")

        logger.info(f"Results saved to {output_file}")
