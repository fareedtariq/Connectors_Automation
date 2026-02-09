import logging
from pathlib import Path
import sys
import pandas as pd

from pages.login_page import LoginPage
from pages.connector_page import ConnectorPage
from pages.prompt_page import PromptPage

from config import (
    PROMPTS_INPUT_CSV,
    RESULTS_OUTPUT_CSV,
    ACTIVE_ENV
)

# ----------------------------
# Create required directories
# ----------------------------
for folder in ['reports', 'data']:
    Path(folder).mkdir(exist_ok=True)

# ----------------------------
# Setup logging
# ----------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reports/test_execution.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main test execution workflow"""
    print("\n" + "=" * 80)
    print("BARIE.AI BACKEND API TESTING")
    print("=" * 80)

    logger.info("TEST EXECUTION STARTED")

    # ----------------------------
    # STEP 1: LOGIN
    # ----------------------------
    logger.info("\n" + "=" * 80)
    logger.info("STEP 1: LOGIN")
    logger.info("=" * 80)

    login_page = LoginPage()
    login_result = login_page.login()

    if not login_result.get('success'):
        logger.error(f"Login failed: {login_result.get('message')}")
        return

    logger.info("[OK] Login successful")
    session = login_page.get_session()

    # ----------------------------
    # STEP 2: CHECK CONNECTOR
    # ----------------------------
    logger.info("\n" + "=" * 80)
    logger.info("STEP 2: CHECK CONNECTOR")
    logger.info("=" * 80)

    connector_name = "hugging_face"
    connector_page = ConnectorPage(session=session)
    connector_status = connector_page.get_connector(connector_name)

    connector_id = connector_status.get("connector_id")
    status = connector_status.get("status", "unknown")

    logger.info(f"Connector: {connector_name}")
    logger.info(f"ID: {connector_id}")
    logger.info(f"Status: {status.upper()}")

    if status.lower() != "connected":
        logger.error("Connector is not connected. Stopping execution.")
        return

    # ----------------------------
    # STEP 3: READ PROMPTS
    # ----------------------------
    logger.info("\n" + "=" * 80)
    logger.info("STEP 3: READ PROMPTS FROM CSV")
    logger.info("=" * 80)

    if not PROMPTS_INPUT_CSV.exists():
        logger.error(f"Prompts CSV not found: {PROMPTS_INPUT_CSV}")
        return

    prompt_page = PromptPage(session=session)
    prompts = prompt_page.read_prompts_from_csv(PROMPTS_INPUT_CSV)

    if not prompts:
        logger.error("No prompts found in CSV")
        return

    logger.info(f"[OK] Loaded {len(prompts)} prompts")

    # ----------------------------
    # STEP 4: EXECUTE PROMPTS
    # ----------------------------
    logger.info("\n" + "=" * 80)
    logger.info("STEP 4: EXECUTE PROMPTS")
    logger.info("=" * 80)

    results = []
    successful = failed = 0

    for i, prompt_data in enumerate(prompts, 1):
        logger.info(f"[{i}/{len(prompts)}] Executing {prompt_data.get('id')}")

        try:
            result = prompt_page.execute_prompt(
                prompt_id=prompt_data.get('id'),
                prompt_text=prompt_data.get('prompt'),
                function_name=prompt_data.get('function_name'),
                test_type=prompt_data.get('test_type'),
                connector_id=connector_id
            )

            results.append(result)
            if result.get('reply_content'):
                successful += 1
            else:
                failed += 1

        except Exception as e:
            logger.exception(e)
            failed += 1

    # ----------------------------
    # STEP 5: SAVE RESULTS
    # ----------------------------
    logger.info("\n" + "=" * 80)
    logger.info("STEP 5: SAVE RESULTS")
    logger.info("=" * 80)

    prompt_page.save_results_to_csv(results, RESULTS_OUTPUT_CSV)

    print("\n" + "=" * 80)
    print("TEST EXECUTION SUMMARY")
    print("=" * 80)
    print(f"Environment: {ACTIVE_ENV.upper()}")
    print(f"Total Prompts: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Results File: {RESULTS_OUTPUT_CSV}")
    print("=" * 80)

    logger.info("TEST EXECUTION COMPLETED")


if __name__ == '__main__':
    main()
