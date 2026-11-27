"""
Project: Hospital Operations & Resource Utilisation Analytics

Purpose:
Generate synthetic hospital admission data for healthcare
operations analysis and statistical modelling practice.

Data Source:
Synthetic data generated programmatically.
No real patient data is used.

Model Version:
Version 2 (Current)

Development History:
- Version 1 (V1):
  Generated patient age and admission type independently
  of department. Length of stay was already department-specific,
  with different baseline ranges assigned to each specialty.

- Version 2 (V2):
  Retained the department-specific LOS structure from V1
  and introduced two additional simulation dependencies:
  1. Age group and length of stay.
  2. Department and admission type.

Reason for Improvement:
Version 1 supported basic analysis of department-level
admission volumes and length of stay. However, it did not
allow us to examine how age groups relate to LOS or how
admission type composition varies across departments.

Version 2 introduces these additional dependencies to
support more detailed multidimensional analysis.

Important:
All probabilities and adjustments are illustrative assumptions.
They are not estimated from real NHS clinical data.
"""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_hospital_data(n_records=1000, seed=42):
    """
    Generate synthetic hospital admission records.

    Parameters
    ----------
    n_records : int
        Number of admission records to generate.

    seed : int
        Random seed to make the simulation reproducible.

    Returns
    -------
    pandas.DataFrame
        Synthetic hospital admission dataset.
    """

    # --------------------------------------------------
    # 1. Set up the random number generator
    # --------------------------------------------------

    # A fixed random seed ensures that the same inputs
    # produce the same simulated dataset.
    # This makes our analysis reproducible.
    rng = np.random.default_rng(seed)

    # --------------------------------------------------
    # 2. Define hospital departments and bed capacities
    # --------------------------------------------------

    # Each department is assigned an illustrative bed capacity.
    # These values are assumptions for this simulation,
    # not actual hospital capacity figures.
    bed_capacities = {
        "Cardiology": 35,
        "General Medicine": 45,
        "Orthopaedics": 30,
        "Respiratory": 25,
        "Surgery": 40,
    }

    departments = list(bed_capacities.keys())

    # --------------------------------------------------
    # 3. Generate patient and admission identifiers
    # --------------------------------------------------

    # Each record currently represents one unique patient admission.
    # Patient IDs and admission IDs are therefore one-to-one.
    # In a future model, patients will be allowed to have
    # multiple admissions so that readmission can be derived.
    patient_ids = [
        f"P{i:04d}" for i in range(1, n_records + 1)
    ]

    admission_ids = [
        f"A{i:04d}" for i in range(1, n_records + 1)
    ]

    # --------------------------------------------------
    # 4. Generate department assignments
    # --------------------------------------------------

    # Department probabilities determine the overall
    # distribution of admissions across departments.
    # They are illustrative assumptions.
    department = rng.choice(
        departments,
        size=n_records,
        p=[0.20, 0.25, 0.15, 0.15, 0.25]
    )

    # --------------------------------------------------
    # 5. Generate admission dates
    # --------------------------------------------------

    # Admissions are distributed across 2025.
    # Discharge dates may extend into 2026 if the stay
    # continues beyond the end of the admission period.
    possible_dates = pd.date_range(
        start="2025-01-01",
        end="2025-12-20",
        freq="D"
    )

    admission_date = rng.choice(
        possible_dates,
        size=n_records
    )

    # --------------------------------------------------
    # 6. Generate patient age and age groups
    # --------------------------------------------------

    # Ages are simulated using a normal distribution.
    # The values are restricted to the range 18-95.
    age = rng.normal(
        loc=58,
        scale=18,
        size=n_records
    ).clip(18, 95).astype(int)

    # Divide continuous age values into clinically
    # interpretable age bands for group-level analysis.
    age_labels = [
        "18-34",
        "35-49",
        "50-64",
        "65-79",
        "80-95"
    ]

    age_group = pd.cut(
        age,
        bins=[18, 35, 50, 65, 80, 96],
        labels=age_labels,
        right=False
    )

    # --------------------------------------------------
    # 7. Generate sex
    # --------------------------------------------------

    # Illustrative demographic distribution.
    # These probabilities are not based on a real population.
    sex = rng.choice(
        ["Female", "Male", "Other"],
        size=n_records,
        p=[0.50, 0.48, 0.02]
    )

    # --------------------------------------------------
    # 8. Generate admission type by department
    # --------------------------------------------------

    # Model assumption:
    # Admission type probabilities vary by department.
    #
    # This allows us to explore differences in the
    # simulated composition of Emergency, Elective
    # and Transfer admissions across departments.
    #
    # Each row of probabilities must sum to 1.
    # The values are illustrative, not empirical estimates.

    admission_probabilities = {
        "Cardiology": [0.45, 0.40, 0.15],
        "General Medicine": [0.65, 0.25, 0.10],
        "Orthopaedics": [0.35, 0.55, 0.10],
        "Respiratory": [0.60, 0.30, 0.10],
        "Surgery": [0.25, 0.65, 0.10],
    }

    admission_types = [
        "Emergency",
        "Elective",
        "Transfer"
    ]

    # Generate each admission type using the probability
    # distribution associated with that admission's department.
    admission_type = np.array([
        rng.choice(
            admission_types,
            p=admission_probabilities[dept]
        )
        for dept in department
    ])

    # --------------------------------------------------
    # 9. Define department-specific LOS ranges
    # --------------------------------------------------

    # Each department has a different baseline LOS range.
    # This represents the assumption that different
    # specialties may have different typical lengths of stay.
    #
    # Unlike V1, which generated integer LOS values directly,
    # V2 first generates continuous random values within
    # department-specific ranges. Age adjustments are then
    # applied before rounding LOS to whole days.

    los_ranges = {
        "Cardiology": (2, 15),
        "General Medicine": (1, 13),
        "Orthopaedics": (2, 22),
        "Respiratory": (2, 15),
        "Surgery": (1, 11),
    }

    # --------------------------------------------------
    # 10. Define age-related LOS adjustments
    # --------------------------------------------------

    # Model assumption:
    # Older age groups receive progressively larger
    # positive LOS adjustments.
    #
    # This is a simplified teaching assumption designed
    # to create an explicit age-LOS relationship.
    # It does not represent an estimated clinical effect.
    age_adjustments = {
        "18-34": -1,
        "35-49": 0,
        "50-64": 1,
        "65-79": 2,
        "80-95": 3,
    }

    # --------------------------------------------------
    # 11. Generate length of stay
    # --------------------------------------------------

    # LOS is generated using two components:
    #
    # A. Department-specific baseline:
    #    Different specialties have different LOS ranges.
    #
    # B. Age-related adjustment:
    #    Older age groups receive larger illustrative
    #    adjustments.
    #
    # Random variation is retained so that patients
    # within the same department and age group do not
    # all have identical lengths of stay.
    #
    # LOS is rounded to whole days and cannot be below 1.

    length_of_stay = np.array([
        max(
            1,
            int(
                round(
                    rng.uniform(*los_ranges[dept])
                    + age_adjustments[str(group)]
                )
            )
        )
        for dept, group in zip(department, age_group)
    ])

    # --------------------------------------------------
    # 12. Calculate discharge dates
    # --------------------------------------------------

    discharge_date = (
        pd.to_datetime(admission_date)
        + pd.to_timedelta(length_of_stay, unit="D")
    )

    # --------------------------------------------------
    # 13. Generate simulated readmission indicator
    # --------------------------------------------------

    # IMPORTANT:
    # This is still a simplified simulated outcome.
    # It is not calculated by checking whether a patient
    # actually has another admission within 30 days.
    #
    # Department-specific probabilities are retained
    # temporarily so that the existing EDA pipeline
    # continues to work.
    #
    # This will be replaced in a later model version
    # using patient-level admission histories.

    readmission_probability = {
        "Cardiology": 0.14,
        "General Medicine": 0.13,
        "Orthopaedics": 0.09,
        "Respiratory": 0.15,
        "Surgery": 0.08,
    }

    readmitted_30d = np.array([
        rng.binomial(
            1,
            readmission_probability[dept]
        )
        for dept in department
    ])

    # --------------------------------------------------
    # 14. Assign department bed capacity
    # --------------------------------------------------

    # This is a department-level illustrative capacity
    # attribute repeated on each admission record.
    #
    # It is NOT daily available bed capacity or actual
    # occupied bed days, so it cannot directly be used
    # to calculate a valid bed occupancy rate.

    bed_capacity = [
        bed_capacities[dept]
        for dept in department
    ]

    # --------------------------------------------------
    # 15. Combine variables into a DataFrame
    # --------------------------------------------------

    data = pd.DataFrame({
        "admission_id": admission_ids,
        "patient_id": patient_ids,
        "admission_date": admission_date,
        "discharge_date": discharge_date,
        "department": department,
        "admission_type": admission_type,
        "age": age,
        "age_group": age_group.astype(str),
        "sex": sex,
        "length_of_stay_days": length_of_stay,
        "readmitted_30d": readmitted_30d,
        "bed_capacity": bed_capacity,
    })

    # Sort records chronologically to make the dataset
    # easier to inspect and analyse.
    data = data.sort_values(
        by="admission_date"
    ).reset_index(drop=True)

    return data


# --------------------------------------------------
# 16. Run the data generation process
# --------------------------------------------------

if __name__ == "__main__":

    # Locate the project root directory.
    project_root = Path(__file__).resolve().parents[1]

    # Generate 1,000 synthetic admission records.
    hospital_data = generate_hospital_data(
        n_records=1000,
        seed=42
    )

    # Create the data directory if it does not exist.
    data_folder = project_root / "data"
    data_folder.mkdir(exist_ok=True)

    # Save the generated dataset as a CSV file.
    output_path = (
        data_folder / "synthetic_hospital_data.csv"
    )

    hospital_data.to_csv(
        output_path,
        index=False
    )

    # Display a summary of the generated dataset.
    print("Synthetic hospital dataset generated successfully!")
    print("Model version: 2")
    print(f"Number of records: {len(hospital_data)}")
    print(
        "Number of departments: "
        f"{hospital_data['department'].nunique()}"
    )
    print(
        f"Number of age groups: {hospital_data['age_group'].nunique()}"
    )
    print(f"Dataset saved to: {output_path}")

    print("\nFirst five records:")
    print(hospital_data.head())
