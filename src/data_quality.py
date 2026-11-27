"""
Check the quality of the synthetic hospital dataset.

This script checks missing values, duplicate records,
data types, and basic data validity.
"""

from pathlib import Path

import pandas as pd


def check_data_quality(data):
    """Perform basic data quality checks."""

    print("\n========== DATASET OVERVIEW ==========")

    # Check the number of rows and columns.
    print(f"Number of rows: {data.shape[0]}")
    print(f"Number of columns: {data.shape[1]}")

    # Display column names.
    print("\nColumn names:")
    print(data.columns.tolist())

    # Check data types.
    print("\n========== DATA TYPES ==========")
    print(data.dtypes)

    # Checking missing values.
    print("\n========== MISSING VALUES ==========")
    missing_values = data.isnull().sum()
    print(missing_values)

    # Checking duplicate records.
    print("\n========== DUPLICATE RECORDS ==========")
    duplicate_rows = data.duplicated().sum()
    duplicate_ids = data["admission_id"].duplicated().sum()

    print(f"Duplicate rows: {duplicate_rows}")
    print(f"Duplicate admission IDs: {duplicate_ids}")

    # Check numerical variables.
    print("\n========== DESCRIPTIVE STATISTICS ==========")
    print(data.describe())

    # Check whether age values are reasonable.
    print("\n========== DATA VALIDATION ==========")

    invalid_age = (
        (data["age"] < 18) | (data["age"] > 95)
    ).sum()

    print(f"Invalid age records: {invalid_age}")

    # Check whether length of stay is positive.
    invalid_los = (
        data["length_of_stay_days"] <= 0
    ).sum()

    print(f"Invalid length of stay records: {invalid_los}")

    # Check whether discharge dates are after admission dates.
    invalid_dates = (
        data["discharge_date"] <= data["admission_date"]
    ).sum()

    print(f"Invalid date records: {invalid_dates}")

    # Check whether categorical values are valid.
    print("\n========== CATEGORY VALIDATION ==========")

    valid_departments = [
        "Cardiology",
        "General Medicine",
        "Orthopaedics",
        "Respiratory",
        "Surgery",
    ]

    valid_admission_types = [
        "Emergency",
        "Elective",
        "Transfer",
    ]

    valid_sex = [
        "Female",
        "Male",
        "Other",
    ]

    invalid_departments = (
        ~data["department"].isin(valid_departments)
    ).sum()

    invalid_admission_types = (
        ~data["admission_type"].isin(valid_admission_types)
    ).sum()

    invalid_sex = (
        ~data["sex"].isin(valid_sex)
    ).sum()

    print(f"Invalid departments: {invalid_departments}")
    print(f"Invalid admission types: {invalid_admission_types}")
    print(f"Invalid sex values: {invalid_sex}")

    # Check consistency between dates and length of stay.
    print("\n========== LOGICAL CONSISTENCY ==========")

    calculated_los = (
        data["discharge_date"] - data["admission_date"]
    ).dt.days

    inconsistent_los = (
        calculated_los != data["length_of_stay_days"]
    ).sum()

    print(f"Inconsistent length of stay records: {inconsistent_los}")

    # Check identifier uniqueness.Here, we assume that each patient corresponds to only one hospitalization record， which may differ from real world situations.
    print("\n========== IDENTIFIER VALIDATION ==========")

    duplicate_patient_ids = data["patient_id"].duplicated().sum()

    print(f"Duplicate patient IDs: {duplicate_patient_ids}")


if __name__ == "__main__":

    # Find the project directory.
    project_root = Path(__file__).resolve().parents[1]

    # Locate the synthetic hospital dataset.
    data_path = (
        project_root
        / "data"
        / "synthetic_hospital_data.csv"
    )

    # Read the CSV file.
    hospital_data = pd.read_csv(
        data_path,
        parse_dates=["admission_date", "discharge_date"]
    )

    # Run data quality checks.
    check_data_quality(hospital_data)

#The synthetic hospital dataset contains 1,000 admission records and 11 variables. Initial data quality checks identified no missing values, duplicate records, invalid categorical values, or inconsistencies between admission dates, discharge dates and length of stay. 