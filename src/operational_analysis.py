
from pathlib import Path

import pandas as pd


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

REPORTS_PATH = PROJECT_ROOT / "outputs" / "reports"

KPI_PATH = REPORTS_PATH / "department_operational_kpis.csv"
ADMISSION_MIX_PATH = REPORTS_PATH / "admission_mix_by_department.csv"

REPORT_PATH = REPORTS_PATH / "operational_analysis_report.txt"


# Load operational KPI tables
kpis = pd.read_csv(KPI_PATH)
admission_mix = pd.read_csv(ADMISSION_MIX_PATH, index_col=0)


# Store findings in a list
findings = []


# 1. Identify department with the highest number of admissions
highest_admissions = kpis.loc[kpis["admissions"].idxmax()]

findings.append(
    f"1. Highest admission volume: {highest_admissions['department']} "
    f"recorded {highest_admissions['admissions']} admissions, "
    "the highest among the departments."
)


# 2. Identify department with the longest average LOS
longest_los = kpis.loc[kpis["mean_los"].idxmax()]

findings.append(
    f"2. Longest average length of stay: {longest_los['department']} "
    f"had a mean LOS of {longest_los['mean_los']:.2f} days."
)


# 3. Identify department with the highest total LOS days
highest_total_los = kpis.loc[kpis["total_los_days"].idxmax()]

findings.append(
    f"3. Highest total LOS days: {highest_total_los['department']} "
    f"accounted for {highest_total_los['total_los_days']} total "
    "hospital stay days."
)


# 4. Identify department with the highest emergency admission percentage
highest_emergency_department = admission_mix["Emergency"].idxmax()
highest_emergency_percentage = admission_mix.loc[
    highest_emergency_department, "Emergency"
]

findings.append(
    f"4. Highest emergency admission share: "
    f"{highest_emergency_department} had "
    f"{highest_emergency_percentage:.2f}% emergency admissions."
)


# 5. Identify department with the highest elective admission percentage
highest_elective_department = admission_mix["Elective"].idxmax()
highest_elective_percentage = admission_mix.loc[
    highest_elective_department, "Elective"
]

findings.append(
    f"5. Highest elective admission share: "
    f"{highest_elective_department} had "
    f"{highest_elective_percentage:.2f}% elective admissions."
)


# 6. Simulated readmission rate
highest_readmission = kpis.loc[
    kpis["simulated_readmission_rate"].idxmax()
]

findings.append(
    f"6. Highest simulated readmission rate: "
    f"{highest_readmission['department']} had a simulated rate of "
    f"{highest_readmission['simulated_readmission_rate']:.2f}%. "
    "This is a synthetic indicator and does not represent real "
    "hospital readmission performance."
)


# 7. Add cautious operational interpretation
findings.append(
    "7. Potential area for investigation: departments with longer "
    "average LOS or higher total LOS days may warrant further "
    "investigation into patient pathways, discharge processes, "
    "and resource planning. These synthetic results do not "
    "establish the cause of longer stays."
)


# Combine findings into a report
report = [
    "HOSPITAL OPERATIONS ANALYSIS",
    "=" * 60,
    "",
    "This report summarises operational patterns in a synthetic",
    "hospital admissions dataset.",
    "",
    "OBSERVED FINDINGS",
    "-" * 60,
    "",
]

report.extend(findings)

report.extend(
    [
        "",
        "IMPORTANT LIMITATIONS",
        "-" * 60,
        "",
        "- The dataset is synthetic and does not represent a real hospital.",
        "- Readmission rates are simulated.",
        "- Findings describe patterns, not causal relationships.",
        "- Bed occupancy cannot be calculated from the current",
        "  department-level bed_capacity field.",
        "",
    ]
)


# Save report
REPORT_PATH.write_text(
    "\n".join(report),
    encoding="utf-8",
)


# Print report to terminal
print("\n".join(report))

print(f"\nReport saved to: {REPORT_PATH}")
