# AQI Frontend + Power BI Logging

This project adds a lightweight Streamlit frontend on top of the AQI prediction workflow and logs every prediction to a CSV file that can be imported directly into Power BI.

## Folder structure

```text
app/
  frontend/
    streamlit_app.py
  backend/
    model_service.py
    logging_service.py
  data/
    prediction_log.csv
dataset.csv
requirements.txt
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the frontend:

```bash
streamlit run app/frontend/streamlit_app.py
```

## R analysis workflow

The project also includes an R implementation for AQI analysis and model reporting:

```powershell
Rscript r/aqi_r_analysis.R
```

Before running it, install the required R packages:

```r
install.packages(c("readr", "dplyr", "ggplot2", "randomForest"))
```

The R script reads `app/data/dataset.csv`, cleans the AQI data, creates summary CSV files, exports charts, trains Random Forest regression/classification models, and saves the report in `r/outputs/`.

## What the app does

- Collects model inputs from a simple UI
- Predicts AQI-related outputs using the backend service
- Displays an input summary and prediction result
- Appends each prediction to `app/data/prediction_log.csv`

## Power BI

Import `app/data/prediction_log.csv` into Power BI. The log already includes:

- Timestamp fields for trend analysis
- Numeric prediction fields for distributions
- AQI category fields for comparison charts
