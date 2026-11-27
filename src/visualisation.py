
"""
Hospital Operations & Resource Utilisation Analytics
Data Visualisation and Key Findings

Creates seven visualisations and a text-based summary report.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def create_visualisations(data, figures_folder, reports_folder):

    # Create output folders if they do not exist.
    figures_folder.mkdir(parents=True, exist_ok=True)
    reports_folder.mkdir(parents=True, exist_ok=True)

    # Define age groups.
    age_labels = ["18-34", "35-49", "50-64", "65-79", "80-95"]

    data = data.copy()

    data["age_group"] = pd.cut(
        data["age"],
        bins=[18, 35, 50, 65, 80, 96],
        labels=age_labels,
        right=False
    )

    # Store all written findings.
    findings = []

    def save_chart(fig, filename, title, summary):
        """Save a chart and record its key finding."""

        fig.tight_layout()

        output_path = figures_folder / filename
        fig.savefig(output_path, dpi=300, bbox_inches="tight")

        plt.close(fig)

        finding = f"{title}\n{summary}\n"

        findings.append(finding)

        print("\n" + "=" * 65)
        print(title)
        print(summary)
        print(f"Chart saved to: {output_path}")

    # --------------------------------------------------
    # 1. Admissions by Department
    # --------------------------------------------------

    admissions = data["department"].value_counts().sort_values()

    fig, ax = plt.subplots(figsize=(9, 5))

    admissions.plot(
        kind="barh",
        ax=ax
    )

    ax.set_title("Hospital Admissions by Department")
    ax.set_xlabel("Number of Admissions")
    ax.set_ylabel("Department")

    for i, value in enumerate(admissions):
        ax.text(value + 2, i, str(value), va="center")

    highest_department = admissions.idxmax()
    highest_count = admissions.max()

    summary = (
        f"{highest_department} recorded the highest number of "
        f"admissions ({highest_count}), representing "
        f"{highest_count / len(data) * 100:.1f}% of all records."
    )

    save_chart(
        fig,
        "01_admissions_by_department.png",
        "1. Admissions by Department",
        summary
    )

    # --------------------------------------------------
    # 2. Average Length of Stay by Department
    # --------------------------------------------------

    los = (
        data.groupby("department")["length_of_stay_days"]
        .mean()
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    los.plot(
        kind="barh",
        ax=ax
    )

    ax.set_title("Average Length of Stay by Department")
    ax.set_xlabel("Average Length of Stay (Days)")
    ax.set_ylabel("Department")

    for i, value in enumerate(los):
        ax.text(value + 0.1, i, f"{value:.2f}", va="center")

    highest_los_department = los.idxmax()
    lowest_los_department = los.idxmin()

    summary = (
        f"{highest_los_department} had the longest average stay "
        f"({los.max():.2f} days), while {lowest_los_department} "
        f"had the shortest ({los.min():.2f} days)."
    )

    save_chart(
        fig,
        "02_average_los_by_department.png",
        "2. Average Length of Stay by Department",
        summary
    )

    # --------------------------------------------------
    # 3. Admission Type Distribution
    # --------------------------------------------------

    admission_types = data["admission_type"].value_counts()

    fig, ax = plt.subplots(figsize=(7, 6))

    ax.pie(
        admission_types,
        labels=admission_types.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax.set_title("Admission Type Distribution")

    highest_type = admission_types.idxmax()

    summary = (
        f"{highest_type} was the most common admission type, "
        f"accounting for {admission_types.max() / len(data) * 100:.1f}% "
        f"of all admissions."
    )

    save_chart(
        fig,
        "03_admission_type_distribution.png",
        "3. Admission Type Distribution",
        summary
    )

    # --------------------------------------------------
    # 4. Overall Age Distribution
    # --------------------------------------------------

    age_distribution = (
        data["age_group"]
        .value_counts()
        .reindex(age_labels, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    age_distribution.plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Patient Age Distribution")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Number of Admissions")
    ax.tick_params(axis="x", rotation=0)

    highest_age_group = age_distribution.idxmax()

    summary = (
        f"The {highest_age_group} age group had the highest number "
        f"of admissions ({age_distribution.max()}), representing "
        f"{age_distribution.max() / len(data) * 100:.1f}% "
        f"of all records."
    )

    save_chart(
        fig,
        "04_overall_age_distribution.png",
        "4. Overall Age Distribution",
        summary
    )

    # --------------------------------------------------
    # 5. Age Distribution by Department (Counts)
    # --------------------------------------------------

    age_by_department = pd.crosstab(
        data["department"],
        data["age_group"]
    ).reindex(columns=age_labels, fill_value=0)

    fig, ax = plt.subplots(figsize=(11, 6))

    age_by_department.plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Age Distribution by Department")
    ax.set_xlabel("Department")
    ax.set_ylabel("Number of Admissions")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Age Group")

    department_age_counts = age_by_department.idxmax(axis=1)

    summary = (
        "The most common age group in each department was: "
        + "; ".join(
            f"{department}: {age_group}"
            for department, age_group in department_age_counts.items()
        )
        + "."
    )

    save_chart(
        fig,
        "05_age_distribution_by_department.png",
        "5. Age Distribution by Department",
        summary
    )

    # --------------------------------------------------
    # 6. Age Group Percentage by Department
    # --------------------------------------------------

    age_percentage = (
        pd.crosstab(
            data["department"],
            data["age_group"],
            normalize="index"
        )
        .reindex(columns=age_labels, fill_value=0)
        .mul(100)
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    age_percentage.plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Age Group Composition by Department")
    ax.set_xlabel("Department")
    ax.set_ylabel("Percentage of Department Admissions (%)")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Age Group")

    highest_older_age_department = (
        age_percentage["80-95"].idxmax()
    )

    summary = (
        f"{highest_older_age_department} had the highest proportion "
        f"of patients aged 80-95 "
        f"({age_percentage.loc[highest_older_age_department, '80-95']:.2f}%)."
    )

    save_chart(
        fig,
        "06_age_percentage_by_department.png",
        "6. Age Group Percentage by Department",
        summary
    )

    # --------------------------------------------------
    # 7. Simulated Readmission Rate
    # --------------------------------------------------

    readmission_rate = (
        data.groupby("department")["readmitted_30d"]
        .mean()
        .mul(100)
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    readmission_rate.plot(
        kind="barh",
        ax=ax
    )

    ax.set_title("Simulated 30-Day Readmission Rate by Department")
    ax.set_xlabel("Simulated Readmission Rate (%)")
    ax.set_ylabel("Department")

    for i, value in enumerate(readmission_rate):
        ax.text(value + 0.2, i, f"{value:.2f}%", va="center")

    highest_readmission_department = readmission_rate.idxmax()

    summary = (
        f"{highest_readmission_department} had the highest simulated "
        f"readmission rate ({readmission_rate.max():.2f}%). "
        "This is based on artificially generated outcomes, "
        "not actual hospital readmission records."
    )

    save_chart(
        fig,
        "07_simulated_readmission_rate.png",
        "7. Simulated Readmission Rate",
        summary
    )

        # --------------------------------------------------
    # 8. Department x Age Group x Length of Stay
    # --------------------------------------------------

    los_analysis = (
        data.groupby(
            ["department", "age_group"],
            observed=False
        )["length_of_stay_days"]
        .agg(["count", "mean", "median"])
        .round(2)
    )

    los_heatmap_data = (
        los_analysis["mean"]
        .unstack()
        .reindex(columns=age_labels)
    )

    print("\n========== LOS BY DEPARTMENT AND AGE GROUP ==========")
    print(los_analysis)

    fig, ax = plt.subplots(figsize=(10, 6))

    image = ax.imshow(
        los_heatmap_data,
        cmap="YlOrRd",
        aspect="auto"
    )

    ax.set_xticks(range(len(age_labels)))
    ax.set_xticklabels(age_labels)

    departments = los_heatmap_data.index.tolist()

    ax.set_yticks(range(len(departments)))
    ax.set_yticklabels(departments)

    ax.set_title("Average Length of Stay by Department and Age Group")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Department")

    for i in range(len(departments)):
        for j in range(len(age_labels)):

            value = los_heatmap_data.iloc[i, j]

            if pd.notna(value):
                ax.text(
                    j, i,
                    f"{value:.1f}",
                    ha="center",
                    va="center"
                )

    fig.colorbar(
        image,
        ax=ax,
        label="Average Length of Stay (Days)"
    )

    highest_los_group = los_analysis["mean"].idxmax()
    highest_los_value = los_analysis["mean"].max()

    highest_group_count = los_analysis.loc[
        highest_los_group, "count"
    ]

    summary = (
        f"{highest_los_group[0]}, age group {highest_los_group[1]}, "
        f"had the highest average length of stay "
        f"({highest_los_value:.2f} days), based on "
        f"{highest_group_count} admission records."
    )

    save_chart(
        fig,
        "08_los_by_department_and_age_group.png",
        "8. Length of Stay by Department and Age Group",
        summary
    )

    los_analysis.to_csv(
        reports_folder / "los_by_department_and_age_group.csv"
    )

    # --------------------------------------------------
    # 9. Admission Type x Department
    # --------------------------------------------------

    admission_by_department = pd.crosstab(
        data["department"],
        data["admission_type"]
    )

    admission_by_department = admission_by_department.reindex(
        columns=["Emergency", "Elective", "Transfer"],
        fill_value=0
    )

    print("\n========== ADMISSION TYPE BY DEPARTMENT ==========")
    print(admission_by_department)

    admission_percentage = (
        admission_by_department
        .div(admission_by_department.sum(axis=1), axis=0)
        .mul(100)
        .round(2)
    )

    print("\n========== ADMISSION TYPE PERCENTAGE BY DEPARTMENT ==========")
    print(admission_percentage)

    # Chart 9: Admission counts.
    fig, ax = plt.subplots(figsize=(10, 6))

    admission_by_department.plot(
        kind="bar",
        stacked=True,
        ax=ax
    )

    ax.set_title("Admission Types by Department - Counts")
    ax.set_xlabel("Department")
    ax.set_ylabel("Number of Admissions")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Admission Type")

    summary = (
        f"Across all departments, there were "
        f"{admission_by_department['Emergency'].sum()} Emergency, "
        f"{admission_by_department['Elective'].sum()} Elective and "
        f"{admission_by_department['Transfer'].sum()} Transfer admissions."
    )

    save_chart(
        fig,
        "09_admission_types_by_department_counts.png",
        "9. Admission Types by Department - Counts",
        summary
    )

    # Chart 10: Admission percentages.
    fig, ax = plt.subplots(figsize=(10, 6))

    admission_percentage.plot(
        kind="bar",
        stacked=True,
        ax=ax
    )

    ax.set_title("Admission Type Composition by Department")
    ax.set_xlabel("Department")
    ax.set_ylabel("Percentage of Department Admissions (%)")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Admission Type")

    highest_emergency_department = (
        admission_percentage["Emergency"].idxmax()
    )

    highest_elective_department = (
        admission_percentage["Elective"].idxmax()
    )

    highest_transfer_department = (
        admission_percentage["Transfer"].idxmax()
    )

    summary = (
        f"Highest Emergency proportion: "
        f"{highest_emergency_department} "
        f"({admission_percentage.loc[highest_emergency_department, 'Emergency']:.2f}%). "
        f"Highest Elective proportion: "
        f"{highest_elective_department} "
        f"({admission_percentage.loc[highest_elective_department, 'Elective']:.2f}%). "
        f"Highest Transfer proportion: "
        f"{highest_transfer_department} "
        f"({admission_percentage.loc[highest_transfer_department, 'Transfer']:.2f}%)."
    )

    save_chart(
        fig,
        "10_admission_types_by_department_percentage.png",
        "10. Admission Type Composition by Department",
        summary
    )

    admission_by_department.to_csv(
        reports_folder / "admission_type_counts_by_department.csv"
    )

    admission_percentage.to_csv(
        reports_folder / "admission_type_percentage_by_department.csv"
    )

    # --------------------------------------------------
    # Export the written findings.
    # --------------------------------------------------

    report_path = reports_folder / "eda_summary.txt"

    with open(report_path, "w", encoding="utf-8") as report:
        report.write(
            "HOSPITAL OPERATIONS & RESOURCE UTILISATION ANALYTICS\n"
            "EXPLORATORY DATA ANALYSIS - KEY FINDINGS\n\n"
        )

        report.write(
            "IMPORTANT METHODOLOGICAL NOTE:\n"
            "This analysis uses synthetic hospital data. "
            "Findings are illustrative and should not be "
            "interpreted as actual hospital performance.\n\n"
        )

        for finding in findings:
            report.write(finding + "\n")

    print("\n" + "=" * 65)
    print("VISUALISATION COMPLETED SUCCESSFULLY")
    print(f"Number of charts generated: {len(findings)}")
    print(f"Summary report saved to: {report_path}")


if __name__ == "__main__":

    # Locate the project directory.
    project_root = Path(__file__).resolve().parents[1]

    # Locate the dataset.
    data_path = (
        project_root
        / "data"
        / "synthetic_hospital_data.csv"
    )

    # Define output folders.
    figures_folder = project_root / "outputs" / "figures"
    reports_folder = project_root / "outputs" / "reports"

    # Load the dataset.
    hospital_data = pd.read_csv(data_path)

    # Generate charts and summaries.
    create_visualisations(
        hospital_data,
        figures_folder,
        reports_folder
    )
