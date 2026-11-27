
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

REPORTS_PATH = PROJECT_ROOT / "outputs" / "reports"
FIGURES_PATH = PROJECT_ROOT / "outputs" / "figures"

KPI_PATH = REPORTS_PATH / "department_operational_kpis.csv"
ADMISSION_MIX_PATH = REPORTS_PATH / "admission_mix_by_department.csv"

FIGURES_PATH.mkdir(parents=True, exist_ok=True)


# Load operational data
kpis = pd.read_csv(KPI_PATH)
admission_mix = pd.read_csv(ADMISSION_MIX_PATH, index_col=0)


# 1. Admissions vs Mean LOS
plt.figure(figsize=(10, 6))

plt.scatter(
    kpis["admissions"],
    kpis["mean_los"],
)

for _, row in kpis.iterrows():
    plt.annotate(
        row["department"],
        (row["admissions"], row["mean_los"]),
        xytext=(5, 5),
        textcoords="offset points",
    )

plt.title("Admissions vs Mean Length of Stay")
plt.xlabel("Number of Admissions")
plt.ylabel("Mean Length of Stay (Days)")
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_PATH / "11_admissions_vs_mean_los.png",
    dpi=300,
)
plt.close()


# 2. Total LOS Days by Department
total_los_sorted = kpis.sort_values(
    "total_los_days",
    ascending=True,
)

plt.figure(figsize=(10, 6))

plt.barh(
    total_los_sorted["department"],
    total_los_sorted["total_los_days"],
)

plt.title("Total Length of Stay Days by Department")
plt.xlabel("Total LOS Days")
plt.ylabel("Department")
plt.tight_layout()

plt.savefig(
    FIGURES_PATH / "12_total_los_days_by_department.png",
    dpi=300,
)
plt.close()


# 3. Admission Type Mix by Department
admission_mix_sorted = admission_mix.sort_values(
    "Emergency",
    ascending=True,
)

admission_mix_sorted.plot(
    kind="barh",
    stacked=True,
    figsize=(10, 6),
)

plt.title("Admission Type Mix by Department")
plt.xlabel("Percentage of Admissions")
plt.ylabel("Department")
plt.legend(title="Admission Type")
plt.tight_layout()

plt.savefig(
    FIGURES_PATH / "13_admission_mix_by_department.png",
    dpi=300,
)
plt.close()


print("Operational dashboard charts generated successfully.")
print(f"Charts saved to: {FIGURES_PATH}")
