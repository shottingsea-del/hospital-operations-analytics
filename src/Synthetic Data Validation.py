
"""
Project: Hospital Operations & Resource Utilisation Analytics

Purpose:
Validate whether Model v2 synthetic data reflects
the predefined simulation assumptions.

Validation areas:
1. Dataset integrity.
2. Department-specific admission type probabilities.
3. Age group and length of stay.
4. Department and length of stay.

Important:
This script validates the internal consistency of the
simulation. It does not establish real-world clinical
relationships or validate against NHS hospital data.
"""

from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Load Model v2 dataset
# --------------------------------------------------

# Locate the project root.
project_root = Path(__file__).resolve().parents[1]

# Explicitly load the current Model v2 dataset.
data_path = project_root / "data" / "synthetic_hospital_data.csv"

data = pd.read_csv(data_path)

print("=" * 65)
print("MODEL V2 VALIDATION")
print("=" * 65)


# --------------------------------------------------
# 2. Dataset integrity checks
# --------------------------------------------------

print("\n1. DATASET INTEGRITY")

print(f"Number of records: {len(data)}")
print(f"Number of columns: {len(data.columns)}")

print(f"Missing values: {data.isnull().sum().sum()}")
print(f"Duplicate admission IDs: {data['admission_id'].duplicated().sum()}")

assert data["admission_id"].is_unique
assert data["age"].between(18, 95).all()
assert data["length_of_stay_days"].ge(1).all()

print("Basic integrity checks passed.")


# --------------------------------------------------
# 3. Validate admission type probabilities
# --------------------------------------------------

print("\n" + "=" * 65)
print("2. DEPARTMENT × ADMISSION TYPE VALIDATION")
print("=" * 65)

# These are the target probabilities used in Model v2.
target_probabilities = {
    "Cardiology": [45, 40, 15],
    "General Medicine": [65, 25, 10],
    "Orthopaedics": [35, 55, 10],
    "Respiratory": [60, 30, 10],
    "Surgery": [25, 65, 10],
}

admission_types = ["Emergency", "Elective", "Transfer"]

# Calculate the actual percentages in the generated dataset.
actual_percentages = pd.crosstab(
    data["department"],
    data["admission_type"],
    normalize="index"
) * 100

actual_percentages = actual_percentages.reindex(
    columns=admission_types,
    fill_value=0
)

target_table = pd.DataFrame(
    target_probabilities,
    index=admission_types
).T

target_table.index.name = "department"

# Calculate the difference between actual and target percentages.
percentage_difference = actual_percentages - target_table

print("\nTarget admission type percentages:")
print(target_table.round(2))

print("\nActual admission type percentages:")
print(actual_percentages.round(2))

print("\nDifference: Actual - Target (percentage points)")
print(percentage_difference.round(2))


# --------------------------------------------------
# 4. Validate age group and length of stay
# --------------------------------------------------

print("\n" + "=" * 65)
print("3. AGE GROUP × LENGTH OF STAY VALIDATION")
print("=" * 65)

age_order = [
    "18-34",
    "35-49",
    "50-64",
    "65-79",
    "80-95"
]

# Calculate the number of records and mean LOS
# within each age group.
age_los_summary = (
    data.groupby("age_group")
    .agg(
        count=("length_of_stay_days", "count"),
        mean_los=("length_of_stay_days", "mean"),
        median_los=("length_of_stay_days", "median")
    )
    .reindex(age_order)
)

print("\nOverall LOS by age group:")
print(age_los_summary.round(2))

# Check whether the overall average LOS increases
# as the age group increases.
overall_means = age_los_summary["mean_los"].dropna()

if overall_means.is_monotonic_increasing:
    print("\nOverall age-LOS trend: Increasing.")
else:
    print("\nOverall age-LOS trend: Not strictly increasing.")
    print("Random variation may explain some differences.")


# --------------------------------------------------
# 5. Validate department × age group × LOS
# --------------------------------------------------

print("\n" + "=" * 65)
print("4. DEPARTMENT × AGE GROUP × LOS VALIDATION")
print("=" * 65)

department_age_los = (
    data.groupby(["department", "age_group"])
    .agg(
        count=("length_of_stay_days", "count"),
        mean_los=("length_of_stay_days", "mean")
    )
    .reindex(
        pd.MultiIndex.from_product(
            [list(target_probabilities.keys()), age_order],
            names=["department", "age_group"]
        )
    )
)

print("\nMean LOS and sample size by department and age group:")
print(department_age_los.round(2))

print("\nDepartment-level age trend checks:")

for department in target_probabilities:

    department_data = department_age_los.loc[department]

    means = department_data["mean_los"]

    # Identify any adjacent age groups where
    # the average LOS decreases rather than increases.
    decreases = []

    for i in range(len(age_order) - 1):

        younger_group = age_order[i]
        older_group = age_order[i + 1]

        younger_mean = means.loc[younger_group]
        older_mean = means.loc[older_group]

        if pd.notna(younger_mean) and pd.notna(older_mean):
            if older_mean < younger_mean:
                decreases.append(
                    f"{younger_group} to {older_group}"
                )

    if decreases:
        print(
            f"{department}: Local decreases detected at "
            f"{', '.join(decreases)}"
        )
    else:
        print(
            f"{department}: No adjacent age-group decreases detected."
        )


# --------------------------------------------------
# 6. Validate department-specific LOS
# --------------------------------------------------

print("\n" + "=" * 65)
print("5. DEPARTMENT-SPECIFIC LOS VALIDATION")
print("=" * 65)

department_los = (
    data.groupby("department")
    ["length_of_stay_days"]
    .agg(["count", "mean", "median", "min", "max"])
    .round(2)
)

print("\nLOS summary by department:")
print(department_los)

longest_department = department_los["mean"].idxmax()
shortest_department = department_los["mean"].idxmin()

print(f"\nLongest average LOS: {longest_department}")
print(f"Shortest average LOS: {shortest_department}")


# --------------------------------------------------
# 7. Final validation summary
# --------------------------------------------------

print("\n" + "=" * 65)
print("MODEL V2 VALIDATION COMPLETED")
print("=" * 65)

print("""
Interpretation:

1. Dataset integrity checks examine whether the generated
   records meet basic structural requirements.

2. Admission type percentages are compared with the
   predefined department-specific probabilities.

3. Age group and LOS summaries examine whether the
   simulated age-related pattern is visible.

4. Department-level summaries examine whether differences
   in baseline LOS remain visible.

Observed differences do not automatically indicate
a coding error. Random sampling can create variation
between target probabilities and actual percentages.
""")
