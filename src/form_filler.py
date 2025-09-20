"""
Form Filler for handling the EFB data entry form.

This module contains the business logic for interacting with the specific
web form on the EFB portal. It uses the BrowserManager's driver to find
elements and simulate user input.

The key strategy is to locate form fields by their visible <label> text,
which is more robust against changes in the website's frontend framework
(e.g., dynamic IDs).
"""
import logging
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
import time
import random
import pandas as pd
import config

class FormFiller:
    """Fills the beneficiary data form on the EFB portal."""

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, config.ELEMENT_WAIT_TIMEOUT_S)

    def _human_like_typing(self, element, text: str):
        """Simulates a human typing character by character with random delays."""
        for char in text:
            delay = random.uniform(config.MIN_TYPING_DELAY_S, config.MAX_TYPING_DELAY_S)
            time.sleep(delay)
            element.send_keys(char)

    def _find_element_by_label_text(self, label_text: str, element_type: str = "input"):
        """
        Finds a form element (input, div for dropdowns, etc.) associated with a given label text.
        """
        logging.debug(f"Finding element for label '{label_text}' with element type '{element_type}'")
        try:
            # Using a more robust XPath that finds the label and then looks for the control in the following sibling div.
            # This is based on the structure: <div class="form-group"><label>...</label><div class="col-lg-9">...control...</div></div>
            label_xpath = f"//label[contains(normalize-space(), '{label_text}')]"
            label_element = self.wait.until(EC.visibility_of_element_located((By.XPATH, label_xpath)))

            # This XPath works by finding the label, moving up to the 'form-group' container,
            # and then finding the desired form control within it.
            control_xpath = f"./ancestor::div[contains(@class, 'form-group')]//{element_type}[1]"

            # Scroll element into view before interacting
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});", label_element)
            time.sleep(0.5)

            element = label_element.find_element(By.XPATH, control_xpath)
            return element
        except (TimeoutException, NoSuchElementException) as e:
            logging.error(f"Could not find form element associated with label: '{label_text}'", exc_info=True)
            raise NoSuchElementException(f"Could not find form element associated with label: '{label_text}'")

    def fill_text_field_by_label(self, label_text: str, value):
        """Finds a text input by its label and types text into it."""
        if pd.isna(value) or str(value).strip() == "":
            logging.info(f"Skipping empty field: '{label_text}'")
            return
        element = self._find_element_by_label_text(label_text, "input")
        element.clear()
        self._human_like_typing(element, str(value))
        logging.info(f"Filled '{label_text}' with '{value}'")

    def select_dropdown_by_label(self, label_text: str, value):
        """Selects an option in an Ant Design dropdown by its label."""
        if pd.isna(value) or str(value).strip() == "":
            logging.info(f"Skipping empty dropdown: '{label_text}'")
            return

        value = str(value).strip()
        dropdown_container = self._find_element_by_label_text(label_text, "div[contains(@class, 'ant-select')]")
        dropdown_container.click()
        time.sleep(1)

        try:
            option_xpath = f"//div[contains(@class, 'ant-select-item-option-content') and normalize-space()='{value}']"
            option_element = self.wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
            option_element.click()
            logging.info(f"Selected '{value}' for dropdown '{label_text}'")
            time.sleep(1) # Wait for any potential dependent UI updates
        except TimeoutException:
            logging.error(f"Could not find option '{value}' for dropdown '{label_text}'")
            # Close the dropdown by sending ESC key to avoid interfering with next steps
            dropdown_container.send_keys(Keys.ESCAPE)
            raise NoSuchElementException(f"Option '{value}' not found for dropdown '{label_text}'")

    def select_date_by_label(self, label_text: str, date_str):
        """Selects a date in an Ant Design date picker."""
        if pd.isna(date_str) or str(date_str).strip() == "":
            logging.info(f"Skipping empty date field: '{label_text}'")
            return

        element = self._find_element_by_label_text(label_text, "input")
        element.click()
        time.sleep(0.5)
        element.send_keys(Keys.CONTROL + "a")
        element.send_keys(Keys.DELETE)
        element.send_keys(str(date_str))
        element.send_keys(Keys.ENTER)
        logging.info(f"Set date for '{label_text}' to '{date_str}'")

    def submit_form(self):
        """Finds and clicks the 'Save' button."""
        try:
            save_button_xpath = "//button[.//span[normalize-space()='حفظ']]"
            save_button = self.wait.until(EC.element_to_be_clickable((By.XPATH, save_button_xpath)))
            save_button.click()
            logging.info("Clicked the 'Save' button.")
            # TODO: Add logic to wait for a success message or navigation after saving.
            # This might involve waiting for a "toast" message or for the URL to change.
            time.sleep(3) # Simple wait for now
        except TimeoutException:
            logging.error("Save button was not found or not clickable in time.")
            raise TimeoutException("Save button was not found or not clickable in time.")

    def fill_form_for_beneficiary(self, record: pd.Series):
        """Orchestrates filling the entire form for one beneficiary record."""
        logging.info("Starting to fill the form.")

        self.fill_text_field_by_label(config.FormLabels.NAME, record[config.Beneficiary.NAME])
        self.select_dropdown_by_label(config.FormLabels.GENDER, record[config.Beneficiary.GENDER])
        self.select_dropdown_by_label(config.FormLabels.NATIONALITY, record[config.Beneficiary.NATIONALITY])
        self.select_date_by_label(config.FormLabels.BIRTH_DATE, record[config.Beneficiary.BIRTH_DATE])
        self.fill_text_field_by_label(config.FormLabels.FAMILY_COUNT, record[config.Beneficiary.FAMILY_COUNT])
        self.select_dropdown_by_label(config.FormLabels.MARITAL_STATUS, record[config.Beneficiary.MARITAL_STATUS])
        self.fill_text_field_by_label(config.FormLabels.PHONE, record[config.Beneficiary.PHONE])

        # Address section with dependent dropdowns
        self.select_dropdown_by_label(config.FormLabels.GOVERNORATE, record[config.Beneficiary.GOVERNORATE])
        # A delay is crucial here for the dependent dropdown to populate
        logging.info("Waiting for dependent dropdowns to populate after selecting governorate...")
        time.sleep(2)

        self.select_dropdown_by_label(config.FormLabels.CENTER, record[config.Beneficiary.CENTER])
        time.sleep(2) # Another delay for the next level

        self.select_dropdown_by_label(config.FormLabels.MAIN_VILLAGE, record[config.Beneficiary.MAIN_VILLAGE])
        self.select_dropdown_by_label(config.FormLabels.SUB_VILLAGE, record[config.Beneficiary.SUB_VILLAGE])

        self.fill_text_field_by_label(config.FormLabels.STREET, record[config.Beneficiary.STREET])
        self.fill_text_field_by_label(config.FormLabels.ADDRESS, record[config.Beneficiary.ADDRESS])
        self.select_date_by_label(config.FormLabels.ENTRY_DATE, record[config.Beneficiary.ENTRY_DATE])

        # TODO: Add logic for filling the family members table if required.

        logging.info("Form filling completed for all fields.")

    def take_screenshot(self, file_path: str):
        """Takes a screenshot of the current view."""
        try:
            self.driver.save_screenshot(file_path)
            logging.info(f"Screenshot saved to {file_path}")
        except Exception as e:
            logging.error(f"Failed to take screenshot: {e}")

if __name__ == '__main__':
    print("FormFiller class is defined. To use it, instantiate it with a Selenium driver.")
