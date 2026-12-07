# Data Engineering Challenge: Medallion ETL Pipeline

> [!IMPORTANT]
> Use the platform you are most productive with: local PySpark (recommended, see
> [Getting Started](./Readme.md#getting-started)), Databricks, Google Colab, BigQuery, or anything
> comparable. AI-assisted IDEs are welcome. Generate as much code as you like, but be ready to explain it.
>
> This is a ~30 minute exercise. Working code and clear reasoning matter more than completeness.

## Goal

Build a small Bronze → Silver → Gold pipeline for the two datasets in the `datasets` directory:

| File                                   | Content                                                          |
| -------------------------------------- | ---------------------------------------------------------------- |
| `annual-co2-emissions-per-country.csv` | Annual CO₂ emissions per country, from https://ourworldindata.org |
| `access-to-electricty.csv`             | Share of the population with access to electricity, from https://data.worldbank.org |

## Tasks

### 1. Bronze: raw ingestion

- Load both CSV files as they are.
- Add lineage metadata, at least a `loaded_at` timestamp.
- Write each dataset to a structured format. Parquet is all you need; use Delta or tables only if your platform
  already provides them (the local setup does not include Delta).

### 2. Silver: cleaned and conformed

- Bring both datasets into the same shape: one row per `country_code` and `year`, with readable column names.
- Keep the years 2000–2023.
- Remove rows without `country_code`, `year` or a measured value.
- Make sure there is exactly one row per `country_code` + `year`.

### 3. Data quality checks

Your pipeline should fail, or at least report loudly, if

- a Silver table contains duplicate keys (`country_code` + `year`),
- a required column contains nulls,
- electricity access is outside 0–100 %.

### 4. Gold (optional)

Join both Silver tables into one analysis-ready table with CO₂ emissions and electricity access per country and year.
Add an aggregation if you like, for example per year.

### 5. Incremental load (optional)

A new CO₂ delivery arrives with 2024 values and a corrected value for Germany 2023:

```csv
Country Name,Code,Year,Annual CO₂ emissions
Germany,DEU,2023,600000000
Germany,DEU,2024,580000000
India,IND,2024,3200000000
```

Show how your pipeline picks it up without creating duplicates, and what happens if the same delivery is loaded twice.

## Deliverables

- Code with short comments on what each layer does and why
- One or two sentences on how to run it
- The output files or tables

Keep table locations configurable (for example one base path) instead of hard-coding them, so the same code could
run against local disk, S3, ADLS or GCS.

## Starting point

After [Getting Started](./Readme.md#getting-started) steps 1–4, create your script or notebook in the
repository folder and start with:

```python
from spark_setup import get_spark

spark = get_spark()
co2 = spark.read.csv("datasets/annual-co2-emissions-per-country.csv", header=True)
co2.show(5)
```
