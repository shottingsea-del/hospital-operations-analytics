"""
Exploratory Data Analysis (EDA)
Hospital Operations & Resource Utilisation Analytics
"""

from pathlib import Path

import pandas as pd


def perform_eda(data):

    # 1. Analyse admissions by department.
    print("\n========== ADMISSIONS BY DEPARTMENT ==========")

    department_admissions = (
        data["department"]
        .value_counts()
    )

    print(department_admissions)

    # 2. Analyse length of stay by department.
    print("\n========== LENGTH OF STAY BY DEPARTMENT ==========")

    los_by_department = (
        data.groupby("department")["length_of_stay_days"]
        .agg(["count", "mean", "median", "min", "max"])
        .round(2)
    )

    print(los_by_department)

    # 3. Analyse admission types.
    print("\n========== ADMISSION TYPE DISTRIBUTION ==========")

    admission_distribution = (
        data["admission_type"]
        .value_counts()
    )

    admission_percentage = (
        data["admission_type"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    print("Admission counts:")
    print(admission_distribution)

    print("\nAdmission percentages:")
    print(admission_percentage)

    # 4. Analyse patient age groups.
    print("\n========== PATIENT AGE GROUPS ==========")

    data["age_group"] = pd.cut(
        data["age"],
        bins=[18, 35, 50, 65, 80, 96],
        labels=[
            "18-34",
            "35-49",
            "50-64",
            "65-79",
            "80-95"
        ],
        right=False
    )

    age_distribution = data["age_group"].value_counts().sort_index()

    print(age_distribution)


    # 4B. Analyse age distribution by department.
    print("\n========== AGE DISTRIBUTION BY DEPARTMENT ==========")

    age_by_department = pd.crosstab(
        data["department"],
        data["age_group"]
    )

    print(age_by_department)

    # 4C. Analyse age group percentages within each department.
    print("\n========== AGE GROUP PERCENTAGE BY DEPARTMENT ==========")

    age_percentage_by_department = pd.crosstab(
        data["department"],
        data["age_group"],
        normalize="index"
    ).mul(100).round(2)

    print(age_percentage_by_department)

    # 5. Analyse simulated readmission rates.
    print("\n========== SIMULATED READMISSION RATE ==========")

    readmission_by_department = (
        data.groupby("department")["readmitted_30d"]
        .mean()
        .mul(100)
        .round(2)
    )

    print(readmission_by_department)


if __name__ == "__main__":

    # Find the project directory.
    project_root = Path(__file__).resolve().parents[1]

    # Load the hospital dataset.
    data_path = (
        project_root
        / "data"
        / "synthetic_hospital_data.csv"
    )

    hospital_data = pd.read_csv(data_path)

    # Perform exploratory data analysis.
    perform_eda(hospital_data)