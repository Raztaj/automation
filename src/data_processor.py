"""
Data Processor for handling CSV file operations.

This module is responsible for:
- Reading beneficiary and family member data from CSV files using Pandas.
- Providing data in a clean, iterable format.
- Updating the beneficiary CSV with the status (Success/Failed) and any error messages.
"""
import pandas as pd
import os
import config

class DataProcessor:
    """Handles reading and writing of CSV data."""

    def __init__(self, beneficiaries_file, family_members_file):
        self.beneficiaries_file = beneficiaries_file
        self.family_members_file = family_members_file
        self.beneficiaries_df = None
        self.family_members_df = None

    def load_data(self):
        """Loads data from the CSV files into pandas DataFrames."""
        print("Loading data from CSV files...")
        if not os.path.exists(self.beneficiaries_file):
            raise FileNotFoundError(f"Beneficiaries file not found at: {self.beneficiaries_file}")
        if not os.path.exists(self.family_members_file):
            raise FileNotFoundError(f"Family members file not found at: {self.family_members_file}")

        self.beneficiaries_df = pd.read_csv(self.beneficiaries_file)
        self.family_members_df = pd.read_csv(self.family_members_file)

        # Initialize status columns if they don't exist
        if config.STATUS_COL not in self.beneficiaries_df.columns:
            self.beneficiaries_df[config.STATUS_COL] = ""
        if config.ERROR_COL not in self.beneficiaries_df.columns:
            self.beneficiaries_df[config.ERROR_COL] = ""

        print("Data loaded successfully.")
        return self.beneficiaries_df, self.family_members_df

    def get_records_to_process(self):
        """
        Returns an iterator for beneficiary records that have not been processed yet.
        A record is considered "unprocessed" if its status is not 'Success'.
        """
        if self.beneficiaries_df is None:
            self.load_data()

        unprocessed_df = self.beneficiaries_df[self.beneficiaries_df[config.STATUS_COL] != config.STATUS_SUCCESS]
        print(f"Found {len(unprocessed_df)} records to process.")
        return unprocessed_df.iterrows()

    def get_family_members(self, beneficiary_national_id):
        """
        Retrieves family members for a given beneficiary national ID.
        """
        if self.family_members_df is None:
            self.load_data()

        return self.family_members_df[
            self.family_members_df[config.F_COL_B_NATIONAL_ID] == beneficiary_national_id
        ]

    def update_status(self, index, status, error_message=""):
        """
        Updates the status and error message for a specific record and saves the file.
        """
        if self.beneficiaries_df is not None:
            self.beneficiaries_df.loc[index, config.STATUS_COL] = status
            self.beneficiaries_df.loc[index, config.ERROR_COL] = error_message

            # Save immediately to ensure progress is not lost
            self.beneficiaries_df.to_csv(self.beneficiaries_file, index=False, encoding='utf-8-sig')
            print(f"Updated status for record index {index} to '{status}'.")

if __name__ == '__main__':
    # Example usage:
    # Create dummy CSV files for testing
    if not os.path.exists(config.DATA_DIR):
        os.makedirs(config.DATA_DIR)

    dummy_beneficiaries = {
        config.B_COL_NAME: ["John Doe", "Jane Smith"],
        config.B_COL_NATIONAL_ID: [12345, 67890],
        config.STATUS_COL: [config.STATUS_SUCCESS, ""] # One success, one pending
    }
    dummy_family = {
        config.F_COL_B_NATIONAL_ID: [12345, 12345, 67890],
        config.F_COL_NAME: ["Child One", "Child Two", "Spouse"]
    }

    pd.DataFrame(dummy_beneficiaries).to_csv(config.BENEFICIARIES_FILE, index=False)
    pd.DataFrame(dummy_family).to_csv(config.FAMILY_MEMBERS_FILE, index=False)

    processor = DataProcessor(config.BENEFICIARIES_FILE, config.FAMILY_MEMBERS_FILE)

    # Get records that need processing
    records_to_process = processor.get_records_to_process()

    for index, record in records_to_process:
        print(f"\nProcessing record index: {index}")
        print(record)

        family = processor.get_family_members(record[config.B_COL_NATIONAL_ID])
        print("Family members:")
        print(family)

        # Simulate processing and update status
        processor.update_status(index, config.STATUS_FAILED, "Example error message.")

    print("\nFinal Beneficiaries CSV:")
    print(pd.read_csv(config.BENEFICIARIES_FILE))
