
from pathlib import Path

import pandas as pd


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "synthetic_hospital_data.csv"

OUTPUT_PATH = PROJECT_ROOT / "outputs" / "reports"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


# Load synthetic hospital data
df = pd.read_csv(DATA_PATH)


# 1. Department-level operational KPIs
department_kpis = (
    df.groupby("department")
    .agg(
        admissions=("admission_id", "count"),
        mean_los=("length_of_stay_days", "mean"),
        median_los=("length_of_stay_days", "median"),
        total_los_days=("length_of_stay_days", "sum"),
        simulated_readmission_rate=("readmitted_30d", "mean"),
    )
    .reset_index()
)


# Convert simulated readmission rate to percentage
department_kpis["simulated_readmission_rate"] *= 100


# 2. Admission type distribution by department
admission_mix = pd.crosstab(
    df["department"],
    df["admission_type"],
    normalize="index",
) * 100


# 3. Age group distribution by department
age_group_distribution = pd.crosstab(
    df["department"],
    df["age_group"],
    normalize="index",
) * 100


# 4. Print results
print("\nDEPARTMENT-LEVEL OPERATIONAL KPIs")
print("=" * 60)

print(
    department_kpis.round(2).to_string(index=False)
)

print("\nADMISSION TYPE DISTRIBUTION (%)")
print("=" * 60)

print(admission_mix.round(2))

print("\nAGE GROUP DISTRIBUTION BY DEPARTMENT (%)")
print("=" * 60)

print(age_group_distribution.round(2))


# 5. Export results
department_kpis.to_csv(
    OUTPUT_PATH / "department_operational_kpis.csv",
    index=False,
)

admission_mix.to_csv(
    OUTPUT_PATH / "admission_mix_by_department.csv"
)

age_group_distribution.to_csv(
    OUTPUT_PATH / "age_group_distribution_by_department.csv"
)


print("\nOperational insights tables exported successfully.")
