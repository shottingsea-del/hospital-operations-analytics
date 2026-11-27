
# Hospital Operations & Resource Utilisation Analytics

*A Python-based Healthcare Analytics & Decision Support Project*

## Project Overview

Project Overview
This project looks into hospital operational data to see how admission activity, length of stay, bed utilisation, and resource allocation play out over time.

It brings together two complementary stages:

1. **Synthetic hospital data analysis** — building and testing a Python healthcare analytics workflow on simulated patient-level admission records.
2. **Public NHS data analysis** — running an analytical workflow against NHS England's publicly available KH03 bed availability and occupancy data to examine real-world aggregate bed utilisation across hospitals.

The project aims to demonstrate data preparation, data quality assessment, exploratory data analysis, visualisation, operational KPI development and evidence-informed management interpretation.

The synthetic and NHS datasets are analysed separately because they represent different data structures and levels of aggregation.

---

## Project Objectives

- Develop a structured Python workflow for healthcare operational data.
- Explore admission volumes, patient characteristics and length-of-stay patterns.
- Assess data quality and validate analytical assumptions.
- Analyse hospital bed availability and occupancy using public NHS open data.
- Identify operational patterns and potential resource allocation questions.
- Translate analytical findings into management-oriented insights and recommendations.

---

## Project Structure

hospital-operations-analytics/
│
├── data/
│   ├── synthetic_hospital_data.csv
│   ├── archive/
│   └── raw/
│       └── kh03_overnight/
│
├── src/
|   ├── archive/
│   ├── generate_data.py
│   ├── data_quality.py
│   ├── eda.py
│   ├── visualisation.py
│   ├── model_validation.py
│   ├── operational_insights.py
│   ├── operational_dashboard.py
│   ├── inspect_kh03.py
│   └── kh03_occupancy_analysis.py
│
├── outputs/
│   ├── figures/
│   └── reports/
│
└── README.md
```

## Environment & How to Run

### Requirements

The project uses Python and the following libraries:

- pandas
- NumPy
- Matplotlib

Install the dependencies in your Python environment before running the scripts.

### Workflow

The project contains two separate analytical workflows.

**1. Synthetic Hospital Data**

Run the scripts in the following order:

1. `src/generate_data.py`
2. `src/data_quality.py`
3. `src/eda.py`
4. `src/visualisation.py`
5. `src/model_validation.py`
6. `src/operational_insights.py`
7. `src/operational_dashboard.py`

This workflow generates the synthetic dataset, performs data quality checks and exploratory analysis, and produces operational insights and visualisations.

**2. NHS England KH03 Analysis**

Download the relevant KH03 overnight CSV files from the [NHS England KH03 website](https://www.england.nhs.uk/statistics/statistical-work-areas/bed-availability-and-occupancy/bed-availability-and-occupancy-kh03/) and place them in `data/raw/kh03_overnight/`.

Run:

1. `src/inspect_kh03.py`
2. `src/kh03_occupancy_analysis.py`

The KH03 workflow produces cleaned data, occupancy trend tables, sector comparisons, capacity and occupancy indices, and supporting figures.

Generated reports and figures are saved in the `outputs/` directory.

---

## Analytical Workflow

### Stage 1 — Synthetic Hospital Data

The initial stage uses simulated patient-level admission records to develop and demonstrate a healthcare analytics workflow.

The workflow includes:

- Synthetic data generation
- Data quality checks
- Exploratory data analysis (EDA)
- Data visualisation
- Operational KPI development
- Synthetic data validation
- Operational insights and dashboard outputs

The synthetic dataset supports methodological exploration and workflow development. It does not represent actual hospital patients or real hospital operational performance.

### Synthetic Data Versioning

The initial synthetic dataset and its data generation script (V1) have been archived for reference and version comparison.

The current synthetic data generation workflow is maintained in the main project files:

- `src/generate_data.py`
- `data/synthetic_hospital_data.csv`

The current version builds upon the initial V1 workflow by introducing age-group adjustments to Length of Stay (LOS) and department-specific admission type probabilities.

Archived V1 files are retained in the `archive/` directories and are not used by the current analytical workflow.

### Stage 2 — NHS England KH03 Data

The second stage applies the analytical workflow to publicly available NHS England bed availability and occupancy data.

The analysis focuses on overnight beds and examines:

- Available and occupied beds
- Overall weighted occupancy trends
- Sector-level occupancy differences
- General & Acute high-occupancy periods
- Changes in bed capacity and utilisation
- Potential operational and management implications

The KH03 analysis is conducted at aggregate reporting level and is not combined directly with the synthetic patient-level dataset.

---

## Synthetic Data Model Development

### Version 1 — Initial Model

The initial model generated synthetic hospital admission records using largely independent random processes.

Department-specific length-of-stay ranges were introduced, while patient age and admission type were generated independently of department-level characteristics.

This version supported basic exploratory data analysis, including admission volumes, patient demographics, length of stay and admission type distributions.

**Limitation:** The model did not explicitly represent relationships between age, department and admission type.

### Version 2 — Structured Simulation Model

Version 2 introduced three explicit simulation dependencies:

1. Department → Length of Stay
2. Age Group → Length of Stay
3. Department → Admission Type

The purpose was to support more meaningful multidimensional analysis and examine how predefined assumptions influence simulated hospital operational patterns.

**Methodological note:** These relationships are predefined simulation assumptions rather than empirically estimated clinical effects. The resulting patterns should not be interpreted as evidence of real-world relationships.

### Future Development — Version 3

Planned improvements include:

- Patient-level admission histories
- Derivation of 30-day readmission from subsequent admission dates
- More realistic modelling of patient characteristics and operational outcomes
- Validation against appropriately sourced real-world aggregate healthcare data

---

## Data Sources

### NHS England — Bed Availability and Occupancy (KH03)

NHS England publishes bed availability and occupancy statistics for NHS organisations in England.

Source: [NHS England — Bed Availability and Occupancy (KH03)](https://www.england.nhs.uk/statistics/statistical-work-areas/bed-availability-and-occupancy/)

This project uses the following overnight data files:

- KH03 Available Overnight
- KH03 Occupied Overnight
- KH03 Occupied by Specialty Overnight

The current sector-level occupancy analysis uses the Available Overnight and Occupied Overnight datasets. The occupied-by-specialty dataset is retained for potential further specialty-level analysis.

### Data Interpretation

KH03 bed numbers represent average beds over the relevant reporting period, derived from bed-day information. Therefore, bed values may be decimal rather than whole numbers.

The analysis matches available and occupied beds using:

- Organisation code
- Sector
- Effective snapshot date

Only records with matching organisation, sector and reporting date are used to calculate occupancy.

---

## Data Quality and Validation

### Synthetic Data Validation

The synthetic data validation stage assesses whether the generated dataset conforms to its predefined structure and simulation assumptions.

This includes checking:

- Missing values and data completeness
- Valid ranges and data types
- Expected category values
- Consistency of simulated relationships
- Plausibility of generated operational variables

These checks validate the integrity and behaviour of the simulation, not the clinical validity of the simulated outcomes.

### KH03 Data Quality Assessment

The KH03 data preparation process includes:

- Duplicate record checks
- Date parsing and standardisation
- Numeric conversion of bed values
- Matching available and occupied records
- Missing and zero-bed checks
- Identification of negative bed values
- Investigation of occupancy rates above 100%

The current data preparation process successfully matched 56,528 available-bed and occupied-bed records using organisation code, sector and effective snapshot date. One available-bed record did not have a corresponding occupied-bed record. No duplicate records were identified in either dataset.

Records with zero available beds also had zero occupied beds. These 0/0 records are excluded from occupancy calculations because the rate is undefined when the denominator is zero.

The cleaned dataset contains 26,251 valid occupancy records.

### Occupancy Rates Above 100%

Occupancy rates above 100% are retained and investigated rather than automatically removed or capped.

A rate above 100% indicates that reported occupied beds exceed reported available beds for that record. This may reflect operational circumstances, reporting definitions or data quality issues and requires further investigation.

Small denominators can also produce unusually high percentages. For example, a record with one available bed and approximately 1.27 occupied beds produces an occupancy rate of approximately 127%.

These records should not automatically be interpreted as evidence of a specific operational cause.

---

## KH03 Analytical Methodology

### Weighted Occupancy Rate

Sector-level and overall occupancy are calculated using aggregated occupied and available beds:

\[
\text{Weighted Occupancy Rate}
=
\frac{\sum \text{Occupied Beds}}
{\sum \text{Available Beds}}
\times 100
\]

This approach weights each organisation's contribution according to its reported bed capacity.

The unweighted mean of organisation-level occupancy rates is not used as the overall weighted occupancy rate.

### Sector-Level Trend Analysis

Occupancy trends are calculated by snapshot date and sector.

The analysis standardises sector labels before aggregation and compares:

- General & Acute
- Mental Illness
- Learning Disabilities
- Maternity

Sector-level results are interpreted in relation to their own service context and bed definitions.

### Index Analysis

To compare relative changes in bed numbers across sectors, the project calculates available-bed and occupied-bed indices.

Each sector uses "2019 Q1 (31 March 2019) as its base period", with a base value of 100.

\[
\text{Index}_t
=
\frac{X_t}{X_0}
\times 100
\]

Where:

- \(X_t\) is the bed number in the current reporting period
- \(X_0\) is the bed number in the base period

An index of 100 indicates the same value as the base period. An index above 100 indicates an increase relative to the base period, while an index below 100 indicates a decrease.

The index is a measure of relative change in bed numbers, not a bed occupancy rate.

### General & Acute High-Occupancy Analysis

The project identifies reporting periods where General & Acute occupancy exceeds 90%.

The 90% threshold is a project-defined analytical threshold used to identify periods of relatively high bed utilisation. It is not an official NHS safety standard.

A `Run_ID` is used to identify consecutive reporting periods above the threshold. This allows the analysis to distinguish isolated high-occupancy quarters from sustained periods of high utilisation.

### Endpoint Comparison: 2019 Q1 to 2024 Q2

The sector-level summary compares the first and final reporting periods in the selected analysis window.

It calculates:

- Percentage change in available beds
- Percentage change in occupied beds
- Occupancy rate change in percentage points

These are endpoint comparisons. They describe the net change between 2019 Q1 and 2024 Q2 and do not imply that the variable increased or decreased continuously throughout the intervening quarters.

---

## KH03 Key Findings

### General & Acute

General & Acute occupancy was 91.22% in June 2024.

Across the 22 reporting periods from 2019 Q1 to 2024 Q2, occupancy exceeded 90% in 11 periods. The analysis also identified several consecutive high-occupancy runs, including periods in 2019 and 2022–2024.

This suggests recurrent periods of high bed utilisation and raises questions about the resilience of available capacity during fluctuations in demand.

### COVID-Period Occupancy Change

General & Acute occupancy decreased from 88.37% in March 2020 to 63.12% in June 2020.

Over the same period:

- Available beds decreased by approximately 9.43%
- Occupied beds decreased by approximately 35.31%

The observed occupancy decline coincided with a substantially larger reduction in occupied beds than in available beds.

This is a descriptive comparison and should not be interpreted as establishing a causal effect of COVID-19.

### Sector Differences

In June 2024, the reported sector-level occupancy rates were:

| Sector | Occupancy |
|---|---:|
| General & Acute | 91.22% |
| Mental Illness | 89.93% |
| Learning Disabilities | 62.56% |
| Maternity | 57.84% |

The differences indicate variation in bed utilisation across sectors. However, occupancy rates alone do not establish whether capacity is excessive, insufficient or appropriately aligned with service demand.

### Capacity and Occupied-Bed Changes

Between 2019 Q1 and 2024 Q2:

- General & Acute available beds increased by 2.54%, while occupied beds increased by 2.01%.
- Learning Disabilities available beds decreased by 23.70%, while occupied beds decreased by 35.48%.
- Maternity available beds decreased by 0.64%, while occupied beds increased by 1.71%.
- Mental Illness available beds decreased by 2.49%, while occupied beds decreased by 1.66%.

These figures represent changes between the selected start and end dates. They do not describe the full quarterly trajectory.

---

## Management Insights and Implications

The following management implications are developed from the descriptive KH03 findings. They should be treated as questions for further operational assessment rather than definitive recommendations based on occupancy alone.

### 1. General & Acute Capacity Resilience

**Finding:** General & Acute occupancy was frequently above the project's 90% analytical threshold during the selected period.

**Management implication:** Review whether available bed capacity is sufficiently resilient to accommodate fluctuations in demand, seasonal pressure and operational disruption.

Further assessment should consider staffing availability, bed closures, discharge delays, patient acuity and local demand patterns.

### 2. Sector-Level Resource Allocation

**Finding:** Occupancy and bed-number changes differ substantially across sectors.

**Management implication:** Consider whether bed capacity and service resources are aligned with current and projected demand across service areas.

This should involve reviewing service-specific demand, patient outcomes, clinical requirements and the operational role of different bed types.

### 3. Learning Disabilities and Maternity

**Finding:** Learning Disabilities and Maternity reported lower occupancy than General & Acute in the latest KH03 snapshot.

**Management hypothesis:** It may be useful to review whether current bed capacity, service configuration and community-based support are appropriately aligned with patient needs.

Potential areas for assessment include:

- Demand for inpatient care
- Community and social care provision
- Discharge pathways
- Patient safety and outcomes
- Staffing and specialist service requirements

Lower occupancy alone does not demonstrate that beds are unnecessary. Any potential bed reduction or reallocation should be evaluated alongside the capacity and effectiveness of alternative services, particularly community and social care support.

### 4. Data-Informed Operational Planning

The KH03 analysis demonstrates how public aggregate data can identify utilisation patterns and potential areas for further investigation.

However, aggregate occupancy data should be combined with local operational information before making specific decisions about bed capacity, staffing or service redesign.

---

## Limitations

### Synthetic Data

- The synthetic dataset does not represent actual hospital patients.
- Relationships between variables are predefined simulation assumptions.
- Simulated 30-day readmission is not derived from real subsequent admissions.
- Synthetic bed-capacity variables do not represent daily bed availability or occupied bed days.
- Synthetic results cannot support real-world clinical or causal conclusions.

### KH03 Data

- KH03 is aggregate-level data and does not provide patient-level admission histories.
- Average bed numbers are not equivalent to real-time available beds.
- Occupancy above 100% requires contextual investigation.
- The 2010–11 reporting change affects comparability across the long-term time series.
- COVID-period changes may reflect changes in service activity, capacity and reporting conditions.
- Low sector occupancy does not by itself prove that beds are avoidable or that capacity should be reduced.
- Aggregate results do not establish the cause of observed operational patterns.

### Interpretation of Management Recommendations

Management implications are exploratory and should be validated against local demand, staffing, patient safety, outcomes, discharge pathways and community service capacity.

The analysis is intended to support decision-making and identify questions for further investigation, rather than replace operational or clinical judgement.

---

## Future Development

Potential future extensions include:

- Further specialty-level KH03 analysis
- More detailed investigation of high-occupancy organisations and sectors
- Integration of additional public healthcare datasets where definitions and reporting levels are compatible
- Development of a more comprehensive operational dashboard
- Further validation of analytical findings against appropriately matched external data
- Refinement of management recommendations using demand, staffing, patient outcomes and community-care indicators

---

## References

1. NHS England. *Bed Availability and Occupancy (KH03).*  
   https://www.england.nhs.uk/statistics/statistical-work-areas/bed-availability-and-occupancy/bed-availability-and-occupancy-kh03/

2. Python Documentation.  
   https://docs.python.org/

3. Pandas Documentation.  
   https://pandas.pydata.org/docs/

4. NumPy Documentation.  
   https://numpy.org/doc/

5. Matplotlib Documentation.  
   https://matplotlib.org/stable/


# AI Usage Declaration

## AI Tools Used

- ChatGPT (OpenAI)

## Purpose of AI Assistance

AI was used as a development and analytical support tool throughout the project, including:

- Initial Python code generation and suggestions for code structure
- Explanation of Python functions, syntax, and analytical methods
- Error identification, and suggestions for code improvement
- Support with designing and refining the analytical workflow
- Assistance with interpreting visualisations, statistical outputs, and analytical findings
- Suggestions for presenting results and developing management implications

## Human Contribution

The project author actively participated in the design, implementation, and refinement of the project workflow.

The author reviewed, tested, debugged, and adapted AI-generated code, and made decisions about the analytical approach, data processing, validation procedures, and interpretation of results.

The author independently reviewed the generated charts, tables, and analytical outputs, and developed the final interpretation of findings and their potential management implications, especially in the "Management Insights and Implications" part.

## Transparency and Responsibility

AI assistance was used as a support tool rather than a substitute for the author's own analytical judgement.

The project author is responsible for the final implementation, methodological decisions, interpretation of results, and verification of the project's outputs. All findings are presented with consideration of the limitations of the synthetic data and the public NHS KH03 dataset.


