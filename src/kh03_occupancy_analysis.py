import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "kh03_overnight"
OUTPUT_PATH = PROJECT_ROOT / "outputs" / "reports"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


# Load raw data
available = pd.read_csv(
    DATA_PATH / "KH03-Available-Overnight-only.csv"
)

occupied = pd.read_csv(
    DATA_PATH / "KH03-Occupied-Overnight-only.csv"
)


# Convert dates with both formats supported
def parse_kh03_dates(series):
    iso_dates = pd.to_datetime(
        series,
        format="%Y-%m-%d",
        errors="coerce",
    )

    dmy_dates = pd.to_datetime(
        series,
        format="%d/%m/%Y",
        errors="coerce",
    )

    return iso_dates.fillna(dmy_dates)


available["Effective_Snapshot_Date"] = parse_kh03_dates(
    available["Effective_Snapshot_Date"]
)

occupied["Effective_Snapshot_Date"] = parse_kh03_dates(
    occupied["Effective_Snapshot_Date"]
)


# Convert bed values to numeric
available["Number_Of_Beds"] = pd.to_numeric(
    available["Number_Of_Beds"]
    .astype(str)
    .str.replace(",", "", regex=False),
    errors="coerce",
)

occupied["Number_Of_Beds"] = pd.to_numeric(
    occupied["Number_Of_Beds"]
    .astype(str)
    .str.replace(",", "", regex=False),
    errors="coerce",
)


# Rename columns for clarity
available = available.rename(
    columns={"Number_Of_Beds": "available_beds"}
)

occupied = occupied.rename(
    columns={"Number_Of_Beds": "occupied_beds"}
)


# Define matching keys
match_keys = [
    "Organisation_Code",
    "Sector",
    "Effective_Snapshot_Date",
]


# Check duplicate records before merging
print("Duplicate available records:")
print(available.duplicated(match_keys).sum())

print("\nDuplicate occupied records:")
print(occupied.duplicated(match_keys).sum())


# Merge available and occupied beds
merged = available.merge(
    occupied,
    on=match_keys,
    how="outer",
    indicator=True,
)


# Check matching status
print("\nMerge status:")
print(merged["_merge"].value_counts())


# Keep records where both datasets matched
matched = merged.loc[
    merged["_merge"] == "both"
].copy()


# Diagnose records excluded from occupancy calculation
print("\nOCCUPANCY DATA QUALITY CHECK")
print("=" * 60)

print(
    "Missing available beds:",
    matched["available_beds"].isna().sum(),
)

print(
    "Missing occupied beds:",
    matched["occupied_beds"].isna().sum(),
)

print(
    "Available beds equal to zero:",
    (matched["available_beds"] == 0).sum(),
)

print(
    "Available beds below zero:",
    (matched["available_beds"] < 0).sum(),
)

print(
    "Occupied beds below zero:",
    (matched["occupied_beds"] < 0).sum(),
)


# Calculate occupancy for records with valid values
diagnostic = matched.loc[
    matched["available_beds"].notna()
    & matched["occupied_beds"].notna()
    & (matched["available_beds"] > 0)
].copy()

diagnostic["occupancy_rate"] = (
    diagnostic["occupied_beds"]
    / diagnostic["available_beds"]
    * 100
)

print(
    "\nOccupancy rates above 100%:",
    (diagnostic["occupancy_rate"] > 100).sum(),
)

print(
    "Occupancy rates above 120%:",
    (diagnostic["occupancy_rate"] > 120).sum(),
)

print("\nHighest occupancy records:")
print(
    diagnostic.nlargest(10, "occupancy_rate")[
        [
            "Organisation_Code",
            "Sector",
            "Effective_Snapshot_Date",
            "available_beds",
            "occupied_beds",
            "occupancy_rate",
        ]
    ].to_string(index=False)
)



# Calculate occupancy only when available beds are positive
valid = matched.loc[
    matched["available_beds"].notna()
    & matched["occupied_beds"].notna()
    & (matched["available_beds"] > 0)
].copy()


valid["occupancy_rate"] = (
    valid["occupied_beds"]
    / valid["available_beds"]
    * 100
)


# Print summary
print("\nKH03 OCCUPANCY ANALYSIS")
print("=" * 60)

print(f"Matched records: {len(matched)}")
print(f"Valid occupancy records: {len(valid)}")

print("\nOccupancy rate summary:")
print(valid["occupancy_rate"].describe().round(2))


# Save cleaned matched data
valid.to_csv(
    OUTPUT_PATH / "kh03_occupancy_cleaned.csv",
    index=False,
)

print("\nCleaned occupancy data exported successfully.")

# Investigate records with zero available beds
zero_available = matched.loc[
    matched["available_beds"] == 0
].copy()

print("\nZERO AVAILABLE BEDS INVESTIGATION")
print("=" * 60)

print("Total records with zero available beds:", len(zero_available))

print(
    "Occupied beds also equal to zero:",
    (zero_available["occupied_beds"] == 0).sum()
)

print(
    "Occupied beds greater than zero:",
    (zero_available["occupied_beds"] > 0).sum()
)

print(
    "Occupied beds missing:",
    zero_available["occupied_beds"].isna().sum()
)

print("\nExamples where available beds are zero but occupied beds are positive:")

print(
    zero_available.loc[
        zero_available["occupied_beds"] > 0,
        [
            "Organisation_Code",
            "Sector",
            "Effective_Snapshot_Date",
            "available_beds",
            "occupied_beds",
        ]
    ].head(10).to_string(index=False)
)


# ============================================================
# OCCUPANCY TREND ANALYSIS
# ============================================================

print("\nOCCUPANCY TREND ANALYSIS")
print("=" * 60)

# Remove records without a valid snapshot date for trend analysis
trend_data = valid.loc[
    valid["Effective_Snapshot_Date"].notna()
].copy()

# Standardise sector names before creating any sector-level summaries
trend_data["Sector"] = trend_data["Sector"].str.strip()
trend_data["Sector"] = trend_data["Sector"].replace({
    "Mental illness": "Mental Illness"
})

# ------------------------------------------------------------
# 1. Calculate weighted occupancy by sector and snapshot date
# ------------------------------------------------------------

sector_trends = (
    trend_data
    .groupby(
        ["Effective_Snapshot_Date", "Sector"],
        as_index=False
    )
    .agg(
        total_available_beds=("available_beds", "sum"),
        total_occupied_beds=("occupied_beds", "sum"),
        organisation_count=("Organisation_Code", "nunique")
    )
)

sector_trends["occupancy_rate"] = (
    sector_trends["total_occupied_beds"]
    / sector_trends["total_available_beds"]
    * 100
)

sector_trends = sector_trends.sort_values(
    ["Sector", "Effective_Snapshot_Date"]
)


# ------------------------------------------------------------
# 2. Calculate overall weighted occupancy by snapshot date
# ------------------------------------------------------------

overall_trends = (
    trend_data
    .groupby("Effective_Snapshot_Date", as_index=False)
    .agg(
        total_available_beds=("available_beds", "sum"),
        total_occupied_beds=("occupied_beds", "sum"),
        organisation_count=("Organisation_Code", "nunique")
    )
)

overall_trends["occupancy_rate"] = (
    overall_trends["total_occupied_beds"]
    / overall_trends["total_available_beds"]
    * 100
)

overall_trends = overall_trends.sort_values(
    "Effective_Snapshot_Date"
)


# ------------------------------------------------------------
# 3. Export trend datasets
# ------------------------------------------------------------

sector_trends.to_csv(
    OUTPUT_PATH / "kh03_sector_occupancy_trends.csv",
    index=False
)

overall_trends.to_csv(
    OUTPUT_PATH / "kh03_overall_occupancy_trends.csv",
    index=False
)


# ------------------------------------------------------------
# 4. Print overall occupancy trend
# ------------------------------------------------------------

print("\nOverall weighted occupancy by snapshot date:")

print(
    overall_trends[
        [
            "Effective_Snapshot_Date",
            "total_available_beds",
            "total_occupied_beds",
            "occupancy_rate"
        ]
    ].to_string(index=False, formatters={
        "total_available_beds": "{:.2f}".format,
        "total_occupied_beds": "{:.2f}".format,
        "occupancy_rate": "{:.2f}".format,
    })
)

# ------------------------------------------------------------
# 5. Plot overall occupancy trend
# ------------------------------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    overall_trends["Effective_Snapshot_Date"],
    overall_trends["occupancy_rate"],
    marker="o",
    markersize=3
)

# Highlight the occupancy drop in June 2020
plt.annotate(
    "2020 Q2: 64.69%",
    xy=(pd.Timestamp("2020-06-30"), 64.69),
    xytext=(pd.Timestamp("2018-01-01"), 70),
    arrowprops=dict(arrowstyle="->"),
    fontsize=10
)

# Mark the KH03 reporting change around 2010-11
plt.axvline(
    pd.Timestamp("2010-06-30"),
    color="gray",
    linestyle="--",
    alpha=0.7
)

plt.text(
    pd.Timestamp("2010-08-01"),
    72,
      "KH03 collection change\n(2010–11)",
    fontsize=9,
    color="gray"
)

plt.title("NHS Overnight Bed Occupancy Over Time")
plt.xlabel("Snapshot Date")
plt.ylabel("Weighted Occupancy Rate (%)")
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    PROJECT_ROOT
    / "outputs"
    / "figures"
    / "kh03_overall_occupancy_trend.png",
    dpi=300
)

plt.close()


# ------------------------------------------------------------
# 6. Plot occupancy trends by sector
# ------------------------------------------------------------

plt.figure(figsize=(12, 6))

for sector in sector_trends["Sector"].dropna().unique():

    sector_data = sector_trends.loc[
        sector_trends["Sector"] == sector
    ]

    plt.plot(
        sector_data["Effective_Snapshot_Date"],
        sector_data["occupancy_rate"],
        marker="o",
        markersize=2,
        label=sector
    )

plt.title("NHS Overnight Bed Occupancy Trends by Sector")
plt.xlabel("Snapshot Date")
plt.ylabel("Weighted Occupancy Rate (%)")
plt.legend(title="Sector")
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    PROJECT_ROOT
    / "outputs"
    / "figures"
    / "kh03_sector_occupancy_trends.png",
    dpi=300
)

plt.close()


print("\nTrend analysis completed successfully.")
print("Trend datasets exported to outputs/reports/")
print("Trend figures exported to outputs/figures/")


# ============================================================
# SECTOR-LEVEL OCCUPANCY ANALYSIS
# ============================================================

print("\nSECTOR-LEVEL OCCUPANCY ANALYSIS")
print("=" * 60)


# ------------------------------------------------------------
# 1. Summarise the latest occupancy rate for each sector
# ------------------------------------------------------------

latest_sector_trends = (
    sector_trends
    .sort_values("Effective_Snapshot_Date")
    .groupby("Sector")
    .tail(1)
    .copy()
)

latest_sector_trends = latest_sector_trends.sort_values(
    "occupancy_rate",
    ascending=False
)

print("\nLatest occupancy rate by sector:")

print(
    latest_sector_trends[
        [
            "Sector",
            "Effective_Snapshot_Date",
            "total_available_beds",
            "total_occupied_beds",
            "occupancy_rate"
        ]
    ].to_string(
        index=False,
        formatters={
            "total_available_beds": "{:.2f}".format,
            "total_occupied_beds": "{:.2f}".format,
            "occupancy_rate": "{:.2f}".format,
        }
    )
)


# ------------------------------------------------------------
# 2. Compare sector occupancy between March and June 2020
# ------------------------------------------------------------

march_2020 = pd.Timestamp("2020-03-31")
june_2020 = pd.Timestamp("2020-06-30")

covid_period = sector_trends.loc[
    sector_trends["Effective_Snapshot_Date"].isin(
        [march_2020, june_2020]
    )
].copy()

covid_comparison = covid_period.pivot(
    index="Sector",
    columns="Effective_Snapshot_Date",
    values="occupancy_rate"
)

covid_comparison = covid_comparison.rename(
    columns={
        march_2020: "occupancy_mar_2020",
        june_2020: "occupancy_jun_2020"
    }
)

# Calculate the change in percentage points
covid_comparison["change_percentage_points"] = (
    covid_comparison["occupancy_jun_2020"]
    - covid_comparison["occupancy_mar_2020"]
)

covid_comparison = covid_comparison.sort_values(
    "change_percentage_points"
)

print("\nSector occupancy change: March to June 2020")
print("(Negative values indicate a decrease in occupancy)")

print(
    covid_comparison.round(2).to_string()
)


# ------------------------------------------------------------
# 3. Export sector comparison results
# ------------------------------------------------------------

latest_sector_trends.to_csv(
    OUTPUT_PATH / "kh03_latest_occupancy_by_sector.csv",
    index=False
)

covid_comparison.to_csv(
    OUTPUT_PATH / "kh03_sector_covid_period_comparison.csv"
)

print("\nSector-level analysis completed.")
print("Sector comparison datasets exported.")



# Recent sector-level occupancy analysis
# Period: 2019 Q1 to 2024 Q2

recent_sector_data = sector_trends.loc[
    (sector_trends["Effective_Snapshot_Date"] >= "2019-01-01")
    & (sector_trends["Effective_Snapshot_Date"] <= "2024-06-30")
].copy()

# Summarise each sector using total occupied and available beds
recent_sector_summary = (
    recent_sector_data
    .groupby("Sector")
    .agg(
        Total_Available_Beds=("total_available_beds", "sum"),
        Total_Occupied_Beds=("total_occupied_beds", "sum"),
        Number_of_Reporting_Periods=("Effective_Snapshot_Date", "nunique"),
        Mean_Quarterly_Occupancy=("occupancy_rate", "mean"),
        Maximum_Quarterly_Occupancy=("occupancy_rate", "max"),
        Periods_Above_85=("occupancy_rate", lambda x: (x > 85).sum()),
        Periods_Above_90=("occupancy_rate", lambda x: (x > 90).sum())
    )
    .reset_index()
)

# Calculate pooled weighted occupancy
recent_sector_summary["Weighted_Occupancy_Rate"] = (
    recent_sector_summary["Total_Occupied_Beds"]
    / recent_sector_summary["Total_Available_Beds"]
    * 100
)

# Sort sectors by weighted occupancy
recent_sector_summary = recent_sector_summary.sort_values(
    "Weighted_Occupancy_Rate",
    ascending=False
)

print("\nRecent Sector-Level Occupancy Summary (2019–2024)")
print(
    recent_sector_summary.to_string(
        index=False,
        formatters={
            "Weighted_Occupancy_Rate": "{:.2f}%".format,
            "Mean_Quarterly_Occupancy": "{:.2f}%".format,
            "Maximum_Quarterly_Occupancy": "{:.2f}%".format
        }
    )
)


# General & Acute high occupancy analysis
# Period: 2019 Q1 to 2024 Q2

general_acute = sector_trends.loc[
    (sector_trends["Sector"] == "General & Acute")
    & (sector_trends["Effective_Snapshot_Date"] >= "2019-01-01")
    & (sector_trends["Effective_Snapshot_Date"] <= "2024-06-30")
].copy()

general_acute = general_acute.sort_values(
    "Effective_Snapshot_Date"
).reset_index(drop=True)

# Identify quarters with occupancy above 90%
general_acute["Above_90"] = (
    general_acute["occupancy_rate"] > 90
)

# Identify consecutive runs of high occupancy
general_acute["Run_ID"] = (
    (~general_acute["Above_90"]).cumsum()
)

high_occupancy_periods = general_acute.loc[
    general_acute["Above_90"]
].copy()

# Count consecutive high-occupancy reporting periods
high_occupancy_runs = (
    high_occupancy_periods
    .groupby("Run_ID")
    .agg(
        Consecutive_Periods=("Effective_Snapshot_Date", "count"),
        Start_Date=("Effective_Snapshot_Date", "min"),
        End_Date=("Effective_Snapshot_Date", "max"),
        Mean_Occupancy=("occupancy_rate", "mean")
    )
    .reset_index(drop=True)
)

high_occupancy_runs = high_occupancy_runs.sort_values(
    "Consecutive_Periods",
    ascending=False
)

print("\nGENERAL & ACUTE: OCCUPANCY ABOVE 90%")
print(
    high_occupancy_periods[
        ["Effective_Snapshot_Date", "occupancy_rate"]
    ].to_string(index=False)
)

print("\nConsecutive periods above 90%:")
print(high_occupancy_runs.to_string(index=False))

# Export detailed results
general_acute.to_csv(
    "outputs/reports/kh03_general_acute_occupancy_detail_2019_2024.csv",
    index=False
)

high_occupancy_periods.to_csv(
    "outputs/reports/kh03_general_acute_high_occupancy_periods.csv",
    index=False
)

high_occupancy_runs.to_csv(
    "outputs/reports/kh03_general_acute_high_occupancy_runs.csv",
    index=False
)

print("\nGeneral & Acute high occupancy analysis completed.")

# General & Acute: available beds vs occupied beds
# 2019–2024

# Identify the snapshot date column
if "Effective_Snapshot_Date" in sector_trends.columns:
    date_col = "Effective_Snapshot_Date"
else:
    date_col = "Snapshot_Date"

# Filter General & Acute data
ga_trend = sector_trends[
    (sector_trends["Sector"] == "General & Acute")
    & (sector_trends[date_col] >= "2019-01-01")
    & (sector_trends[date_col] <= "2024-06-30")
].copy()

ga_trend = ga_trend.sort_values(date_col)

# Calculate quarter-to-quarter changes
ga_trend["available_beds_change"] = (
    ga_trend["total_available_beds"].diff()
)

ga_trend["occupied_beds_change"] = (
    ga_trend["total_occupied_beds"].diff()
)

ga_trend["available_beds_change_pct"] = (
    ga_trend["total_available_beds"].pct_change() * 100
)

ga_trend["occupied_beds_change_pct"] = (
    ga_trend["total_occupied_beds"].pct_change() * 100
)

# Display the main trend table
print("\nGeneral & Acute: Bed Availability and Occupancy")
print("2019–2024")

print(
    ga_trend[
        [
            date_col,
            "total_available_beds",
            "total_occupied_beds",
            "occupancy_rate",
            "available_beds_change_pct",
            "occupied_beds_change_pct",
        ]
    ].round(2).to_string(index=False)
)

# Display periods with occupancy above 90%
high_occupancy = ga_trend[
    ga_trend["occupancy_rate"] > 90
].copy()

print("\nPeriods with Occupancy Above 90%")

print(
    high_occupancy[
        [
            date_col,
            "total_available_beds",
            "total_occupied_beds",
            "occupancy_rate",
            "available_beds_change_pct",
            "occupied_beds_change_pct",
        ]
    ].round(2).to_string(index=False)
)

# Export the analysis
output_dir = Path("outputs/reports")
output_dir.mkdir(parents=True, exist_ok=True)

ga_trend.to_csv(
    output_dir / "kh03_general_acute_beds_trend_2019_2024.csv",
    index=False
)

# Plot available and occupied beds over time
plt.figure(figsize=(12, 6))

plt.plot(
    ga_trend[date_col],
    ga_trend["total_available_beds"],
    marker="o",
    label="Available beds"
)

plt.plot(
    ga_trend[date_col],
    ga_trend["total_occupied_beds"],
    marker="o",
    label="Occupied beds"
)

plt.title(
    "General & Acute: Available vs Occupied Beds (2019–2024)"
)

plt.xlabel("Snapshot date")
plt.ylabel("Average number of beds")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

figure_dir = Path("outputs/figures")
figure_dir.mkdir(parents=True, exist_ok=True)

plt.savefig(
    figure_dir / "kh03_general_acute_available_vs_occupied_beds.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

date_col = "Effective_Snapshot_Date"

sector_comparison = sector_trends.copy()

sector_comparison[date_col] = pd.to_datetime(
    sector_comparison[date_col]
)

sector_comparison = sector_comparison[
    (sector_comparison[date_col] >= "2019-01-01")
    & (sector_comparison[date_col] <= "2024-06-30")
].copy()

sector_comparison = sector_comparison.sort_values(
    ["Sector", date_col]
)

# Check the base period for each sector
# Confirm that every sector starts from 2019 Q1
expected_base_date = pd.Timestamp("2019-03-31")

base_period_check = (
    sector_comparison
    .groupby("Sector")
    .head(1)
)

print("\nBase Period Check")
print(
    base_period_check[
        ["Sector", date_col]
    ].to_string(index=False)
)

if not (base_period_check[date_col] == expected_base_date).all():
    raise ValueError(
        "Base period is not 2019 Q1 for every sector. "
        "Please check the filtered data."
    )

print("Base period confirmed: 2019 Q1.")

# Calculate indexed bed numbers
# First reporting period for each sector = 100

sector_comparison["available_beds_index"] = (
    sector_comparison.groupby("Sector")["total_available_beds"]
    .transform(lambda x: x / x.iloc[0] * 100)
)

sector_comparison["occupied_beds_index"] = (
    sector_comparison.groupby("Sector")["total_occupied_beds"]
    .transform(lambda x: x / x.iloc[0] * 100)
)

# Get the first and latest reporting period for each sector
sector_summary = (
    sector_comparison.groupby("Sector")
    .agg(
        start_date=(date_col, "min"),
        end_date=(date_col, "max"),
        start_available_beds=("total_available_beds", "first"),
        end_available_beds=("total_available_beds", "last"),
        start_occupied_beds=("total_occupied_beds", "first"),
        end_occupied_beds=("total_occupied_beds", "last"),
        start_occupancy=("occupancy_rate", "first"),
        end_occupancy=("occupancy_rate", "last"),
    )
    .reset_index()
)

sector_summary["available_beds_change_pct"] = (
    (
        sector_summary["end_available_beds"]
        - sector_summary["start_available_beds"]
    )
    / sector_summary["start_available_beds"]
    * 100
)

sector_summary["occupied_beds_change_pct"] = (
    (
        sector_summary["end_occupied_beds"]
        - sector_summary["start_occupied_beds"]
    )
    / sector_summary["start_occupied_beds"]
    * 100
)

sector_summary["occupancy_change_pp"] = (
    sector_summary["end_occupancy"]
    - sector_summary["start_occupancy"]
)

print("\nSector-level Bed Capacity and Occupancy Change")
print("2019 Q1 to 2024 Q2")

print(
    sector_summary[
        [
            "Sector",
            "start_available_beds",
            "end_available_beds",
            "available_beds_change_pct",
            "start_occupied_beds",
            "end_occupied_beds",
            "occupied_beds_change_pct",
            "start_occupancy",
            "end_occupancy",
            "occupancy_change_pp",
        ]
    ].round(2).to_string(index=False)
)

# Export summary and indexed trend data
output_dir = Path("outputs/reports")
output_dir.mkdir(parents=True, exist_ok=True)

sector_summary.to_csv(
    output_dir / "kh03_sector_capacity_occupancy_change_2019_2024.csv",
    index=False
)

sector_comparison.to_csv(
    output_dir / "kh03_sector_indexed_bed_trends_2019_2024.csv",
    index=False
)

# Plot indexed available beds
plt.figure(figsize=(12, 6))

for sector in sector_comparison["Sector"].unique():
    sector_data = sector_comparison[
        sector_comparison["Sector"] == sector
    ]

    plt.plot(
        sector_data[date_col],
        sector_data["available_beds_index"],
        marker="o",
        label=sector
    )

plt.axhline(100, linestyle="--", alpha=0.5)

plt.title("Indexed Available Beds by Sector (2019–2024)")
plt.xlabel("Snapshot date")
plt.ylabel("Available beds index (2019 Q1 = 100)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

figure_dir = Path("outputs/figures")
figure_dir.mkdir(parents=True, exist_ok=True)

plt.savefig(
    figure_dir / "kh03_sector_available_beds_index_2019_2024.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Plot indexed occupied beds
plt.figure(figsize=(12, 6))

for sector in sector_comparison["Sector"].unique():
    sector_data = sector_comparison[
        sector_comparison["Sector"] == sector
    ]

    plt.plot(
        sector_data[date_col],
        sector_data["occupied_beds_index"],
        marker="o",
        label=sector
    )

plt.axhline(100, linestyle="--", alpha=0.5)

plt.title("Indexed Occupied Beds by Sector (2019–2024)")
plt.xlabel("Snapshot date")
plt.ylabel("Occupied beds index (2019 Q1 = 100)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    figure_dir / "kh03_sector_occupied_beds_index_2019_2024.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nSector-level capacity and occupancy comparison completed.")