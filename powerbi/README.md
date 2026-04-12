# Power BI Integration Guide

This folder contains R scripts and a suggested layout for the Power BI part of the AQI project.

## Goal

Use Power BI with R visuals to show:

- key statistics
- trend lines
- model predictions
- insights/storytelling
- at least two advanced custom visuals made with `ggplot2`

## Files

- `r_visual_trend_by_month.R`: line chart for AQI trend by month and pollutant
- `r_visual_category_distribution.R`: AQI category distribution chart by state
- `insights_summary_template.md`: sample storytelling points for your report/demo

## Power BI Data Setup

Import these CSV files into Power BI:

- `app/data/prediction_log.csv`
- `r/outputs/cleaned_aqi_dataset_r.csv`
- `r/outputs/state_summary_r.csv`
- `r/outputs/pollutant_summary_r.csv`

Recommended:

1. Run `Rscript r/aqi_r_analysis.R` first so the `r/outputs/` files exist.
2. In Power BI Desktop, use `Get Data -> Text/CSV` to load the files.
3. In `Transform Data`, fix data types:
   - `prediction_timestamp` as Date/Time
   - `prediction_date` as Date
   - `selected_year` as Whole Number
   - `pollutant_avg` as Decimal Number
4. Create relationships only if you need them. For a simple student project, one fact table plus a few supporting summary tables is enough.

## Recommended Dashboard Layout

Page 1: Executive Overview

- Card: total predictions
- Card: average predicted AQI
- Card: latest AQI category
- Line chart: prediction trend over time
- R visual 1: monthly AQI trend by pollutant
- Slicer: state
- Slicer: pollutant

Page 2: Air Quality Storytelling

- R visual 2: AQI category distribution by state
- Clustered bar chart: top polluted states
- Table: recent predictions
- Text box: insights summary from `insights_summary_template.md`

## How To Use The R Visual Scripts

For each R visual in Power BI:

1. Add an `R visual` to the report canvas.
2. Drag the required columns into the Values field well.
3. Paste the corresponding script from this folder into the R script editor.
4. Make sure R is configured in Power BI:
   `File -> Options and settings -> Options -> R scripting`

## Required Fields For The Scripts

### `r_visual_trend_by_month.R`

Add these columns to the R visual:

- `selected_year`
- `selected_month`
- `pollutant_id`
- `pollutant_avg`

### `r_visual_category_distribution.R`

Add these columns to the R visual:

- `state`
- `predicted_aqi_category` or `aqi_category`
- `pollutant_avg`

## Important Project Note

The `powerbi/` folder is excluded from Docker through `.dockerignore`, so the Docker image contains only the application components, not the Power BI module.
