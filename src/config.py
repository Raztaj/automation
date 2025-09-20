"""
Configuration file for the EFB automation bot.

This file contains all the settings, constants, and file paths used
throughout the application. Centralizing configuration makes the bot
easier to manage and update without changing the core logic.
"""

# --- Browser Settings ---
CHROME_DEBUGGER_URL = "http://127.0.0.1:9222"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
TARGET_URL = "https://cr.efb-eg.org/BFOperations/BeneficiaryPages/Tekaya/1/15" # URL of the data entry form

# --- File Paths ---
DATA_DIR = "data"
BENEFICIARIES_FILE = f"{DATA_DIR}/beneficiaries.csv"
FAMILY_MEMBERS_FILE = f"{DATA_DIR}/family_members.csv"

LOGS_DIR = "logs"
LOG_FILE = f"{LOGS_DIR}/automation.log"

ERROR_SCREENSHOTS_DIR = "error_screenshots"

# --- Automation Settings ---
MIN_TYPING_DELAY_S = 0.05  # Minimum delay between keystrokes
MAX_TYPING_DELAY_S = 0.25  # Maximum delay between keystrokes
ELEMENT_WAIT_TIMEOUT_S = 15  # Increased timeout for reliability on slow pages

# --- Status Reporting ---
STATUS_COL = "automation_status"
STATUS_SUCCESS = "Success"
STATUS_FAILED = "Failed"
ERROR_COL = "error_message"


# --- CSV Column Names (Beneficiary) ---
# These must match the headers in beneficiaries.csv
class Beneficiary:
    NAME = "full_name"
    NATIONAL_ID = "national_id"
    GENDER = "gender"
    NATIONALITY = "nationality"
    BIRTH_DATE = "birth_date"
    FAMILY_COUNT = "family_member_count"
    MARITAL_STATUS = "marital_status"
    PHONE = "phone_number"
    GOVERNORATE = "governorate"
    CENTER = "center"
    MAIN_VILLAGE = "main_village"
    SUB_VILLAGE = "sub_village"
    STREET = "street"
    ADDRESS = "current_address"
    ENTRY_DATE = "egypt_entry_date"

# --- Form Field Labels ---
# These must match the visible label text on the web form
class FormLabels:
    NAME = "الاسم ثلاثي"
    GENDER = "نوع الحاله"
    NATIONALITY = "الجنسية"
    BIRTH_DATE = "تاريخ الميلاد"
    FAMILY_COUNT = "عدد افراد الاسرة"
    MARITAL_STATUS = "الحالة الاجتماعية"
    PHONE = "رقم التليفون"
    GOVERNORATE = "المحافظه"
    CENTER = "قسم \\ مركز" # Note the escaped backslash for the regex-like matching in XPath
    MAIN_VILLAGE = "شياخة \\ قرية رئيسية"
    SUB_VILLAGE = "قرية تابعة"
    STREET = "عزبه / نجع/منطقة/شارع"
    ADDRESS = "عنوان السكن الحالي"
    ENTRY_DATE = "تاريخ الدخول مصر"

# --- CSV Column Names (Family Members) ---
# These must match the headers in family_members.csv
class Family:
    B_NATIONAL_ID = "beneficiary_national_id"
    NAME = "family_member_name"
    NATIONAL_ID = "national_id"
    PASSPORT = "passport_number"
    RELATIONSHIP = "relationship"
    AGE = "age"
    IS_INCLUDED = "is_included"
