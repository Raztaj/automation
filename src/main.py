"""
Main script to run the EFB data entry automation bot.

This script orchestrates the entire process:
1. Sets up logging.
2. Initializes the browser connection.
3. Reads data from the input CSV files.
4. Iterates through records, filling the form for each.
5. Handles errors and reports the final status.
"""
import logging
import time
import os
from datetime import datetime

import config
from browser_manager import BrowserManager
from data_processor import DataProcessor
from form_filler import FormFiller

def setup_logging():
    """Configures the logging for the application."""
    if not os.path.exists(config.LOGS_DIR):
        os.makedirs(config.LOGS_DIR)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    logging.info("Logging configured.")

def main():
    """Main function to run the automation bot."""
    logging.info("="*50)
    logging.info("EFB Automation Bot Started")
    logging.info("="*50)

    browser_manager = None
    try:
        # Initialize data processor
        data_processor = DataProcessor(
            beneficiaries_file=config.BENEFICIARIES_FILE,
            family_members_file=config.FAMILY_MEMBERS_FILE
        )

        # Load data and get records to be processed
        records_to_process = list(data_processor.get_records_to_process())
        if not records_to_process:
            logging.info("No new records to process. Exiting.")
            return

        # Connect to the browser
        browser_manager = BrowserManager(config.CHROME_DEBUGGER_URL)
        driver = browser_manager.connect()

        # Process each record
        for index, record in records_to_process:
            logging.info(f"--- Processing record for: {record.get(config.B_COL_NAME, 'N/A')} (Index: {index}) ---")

            try:
                # Open a new tab for a clean slate
                browser_manager.open_new_tab(config.TARGET_URL)
                time.sleep(2) # Give the page a moment to load

                form_filler = FormFiller(driver)

                # Fill the form using the data from the current record
                form_filler.fill_form_for_beneficiary(record)

                # Submit the form
                form_filler.submit_form()

                # TODO: Add logic here to verify successful submission.
                # For now, we'll assume it succeeded if no exceptions were thrown.
                time.sleep(3) # Wait for navigation/toast message

                # Update status to Success
                data_processor.update_status(index, config.STATUS_SUCCESS)
                logging.info(f"Successfully processed record index {index}.")

            except Exception as e:
                logging.error(f"An error occurred while processing record index {index}: {e}", exc_info=True)

                # Take a screenshot for debugging
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_path = os.path.join(config.ERROR_SCREENSHOTS_DIR, f"error_{index}_{timestamp}.png")

                # The FormFiller instance might not be created if the error is early
                if 'form_filler' in locals() and form_filler.driver:
                    form_filler.take_screenshot(screenshot_path)
                    logging.info(f"Error screenshot saved to {screenshot_path}")
                else:
                    logging.warning("Could not take screenshot as driver was not available.")

                # Update status to Failed
                data_processor.update_status(index, config.STATUS_FAILED, str(e))

            finally:
                # Close the current tab to be ready for the next record
                if browser_manager and browser_manager.driver:
                    browser_manager.close_current_tab()
                time.sleep(1)

    except Exception as e:
        logging.critical(f"A critical error occurred in the main script: {e}", exc_info=True)

    finally:
        logging.info("="*50)
        logging.info("Automation Bot Finished")
        logging.info("="*50)


if __name__ == "__main__":
    setup_logging()
    main()
