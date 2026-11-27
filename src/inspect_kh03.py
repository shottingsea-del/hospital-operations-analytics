
from pathlib import Path

import pandas as pd


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "kh03_overnight"


# Find the three downloaded CSV files
csv_files = list(DATA_PATH.glob("*.csv"))

print(f"Found {len(csv_files)} CSV files.")


# Inspect each CSV file
for file_path in csv_files:
    print("\n" + "=" * 70)
    print(f"FILE: {file_path.name}")
    print("=" * 70)

    df = pd.read_csv(file_path)


    # Check date coverage
    date_column = "Effective_Snapshot_Date"

    dates = pd.to_datetime(
        df[date_column],
        dayfirst=True,
        errors="coerce",
    )

    print("\nDate range:")
    print("Earliest date:", dates.min())
    print("Latest date:", dates.max())

    print("\nNumber of unique dates:")
    print(dates.nunique())

    print("\nRecords per date:")
    print(dates.value_counts().sort_index().head(10))

    # Check bed values
    bed_values = pd.to_numeric(
        df["Number_Of_Beds"].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    )

    print("\nBed value summary:")
    print(bed_values.describe())

    print("\nNumber of invalid or missing bed values:")
    print(bed_values.isna().sum())


    print(f"Number of rows: {df.shape[0]}")
    print(f"Number of columns: {df.shape[1]}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDate-related columns:")
    date_columns = [
        column
        for column in df.columns
        if "date" in column.lower()
        or "period" in column.lower()
        or "year" in column.lower()
        or "quarter" in column.lower()
    ]

    print(date_columns)
