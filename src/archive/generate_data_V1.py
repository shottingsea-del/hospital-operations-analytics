
"""
Project: Hospital Operations & Resource Utilisation Analytics

Purpose:
Generate synthetic hospital admission data.

Data Source:
Synthetic data generated programmatically.
No real patient data is used.

Model Version: 1 (Archived)

Development Status:
Historical baseline model.

This version is retained for reproducibility
and comparison with subsequent model versions.
"""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_hospital_data(n_records=1000, seed=42):
    """Generate a synthetic hospital admissions dataset."""

    # Set a random number generator.
    rng = np.random.default_rng(seed)

    # Define hospital departments and their bed capacities.
    bed_capacities = {
        "Cardiology": 35,
        "General Medicine": 45,
        "Orthopaedics": 30,
        "Respiratory": 25,
        "Surgery": 40,
    }

    departments = list(bed_capacities.keys())

    # Generate patient and admission IDs.
    patient_ids = [
        f"P{i:04d}" for i in range(1, n_records + 1)
    ]

    admission_ids = [
        f"A{i:04d}" for i in range(1, n_records + 1)
    ]

    # Randomly assign departments.
    department = rng.choice(
        departments,
        size=n_records,
        p=[0.20, 0.25, 0.15, 0.15, 0.25]
    )

    # Generate admission dates during 2025.
    possible_dates = pd.date_range(
        start="2025-01-01",
        end="2025-12-20",
        freq="D"
    )

    admission_date = rng.choice(
        possible_dates,
        size=n_records
    )

    # Generate age.
    age = rng.normal(
        loc=58,
        scale=18,
        size=n_records
    ).clip(18, 95).astype(int)

    # Generate sex.
    sex = rng.choice(
        ["Female", "Male", "Other"],
        size=n_records,
        p=[0.50, 0.48, 0.02]
    )

    # Generate admission types.
    admission_type = rng.choice(
        ["Emergency", "Elective", "Transfer"],
        size=n_records,
        p=[0.45, 0.45, 0.10]
    )

    # Generate length of stay based on department.
    los_ranges = {
        "Cardiology": (2, 15),
        "General Medicine": (1, 13),
        "Orthopaedics": (2, 22),
        "Respiratory": (2, 15),
        "Surgery": (1, 11),
    }

    length_of_stay = np.array([
        rng.integers(*los_ranges[dept])
        for dept in department
    ])

    # Calculate discharge dates.
    discharge_date = (
        pd.to_datetime(admission_date)
        + pd.to_timedelta(length_of_stay, unit="D")
    )

    # Generate a simulated 30-day readmission indicator.
    readmission_probability = {
        "Cardiology": 0.14,
        "General Medicine": 0.13,
        "Orthopaedics": 0.09,
        "Respiratory": 0.15,
        "Surgery": 0.08,
    }

    readmitted_30d = np.array([
        rng.binomial(1, readmission_probability[dept])
        for dept in department
    ])

    # Assign bed capacity to each admission.
    bed_capacity = [
        bed_capacities[dept]
        for dept in department
    ]

    # Combine all variables into a DataFrame.
    data = pd.DataFrame({
        "admission_id": admission_ids,
        "patient_id": patient_ids,
        "admission_date": admission_date,
        "discharge_date": discharge_date,
        "department": department,
        "admission_type": admission_type,
        "age": age,
        "sex": sex,
        "length_of_stay_days": length_of_stay,
        "readmitted_30d": readmitted_30d,
        "bed_capacity": bed_capacity,
    })

    # Sort records by admission date.
    data = data.sort_values(
        by="admission_date"
    ).reset_index(drop=True)

    return data


if __name__ == "__main__":

    # Locate the project root directory.
    # This file is inside src/archive/,
    # so parents[2] points to the project root.
    project_root = Path(__file__).resolve().parents[2]

    # Generate 1,000 Model v1 synthetic hospital records.
    hospital_data = generate_hospital_data(n_records=1000)

    # Save Model v1 data in a separate archive folder.
    # This prevents Model v1 from overwriting Model v2.
    data_folder = project_root / "data" / "archive"
    data_folder.mkdir(parents=True, exist_ok=True)

    output_path = data_folder / "synthetic_hospital_data_v1.csv"

    hospital_data.to_csv(output_path, index=False)

    # Display a summary.
    print("Model v1 dataset generated successfully!")
    print(f"Number of records: {len(hospital_data)}")
    print(f"Number of departments: {hospital_data['department'].nunique()}")
    print(f"Number of columns: {len(hospital_data.columns)}")
    print(f"Dataset saved to: {output_path}")

    print("\nFirst five records:")
    print(hospital_data.head())