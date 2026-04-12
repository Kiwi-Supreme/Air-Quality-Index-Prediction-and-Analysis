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

Default demo login:

```text
Username: admin
Password: aqi123
```

You can override these with Streamlit secrets (`APP_USERNAME`, `APP_PASSWORD`) or environment variables (`AQI_APP_USERNAME`, `AQI_APP_PASSWORD`).
New users can also create local accounts from the login screen. User credentials are stored in `app/data/users.json` with SHA-256 password hashes for lightweight demo authentication.

## R analysis workflow

The project includes three R implementations so the DS project has multiple R-based tasks:

```powershell
Rscript r/aqi_r_api_ingestion.R
Rscript r/aqi_r_analysis.R
Rscript r/aqi_r_clustering.R
Rscript r/aqi_r_map_dashboard.R
```

Before running them, install the required R packages:

```r
install.packages(c("httr", "jsonlite", "readr", "dplyr", "ggplot2", "randomForest", "shiny", "leaflet", "htmltools"))
```

- `r/aqi_r_api_ingestion.R` fetches AQI-related location data from the OpenAQ API using an API key, handles pagination, converts JSON into an R data frame, and saves an API request log for documentation.
- `r/aqi_r_analysis.R` handles cleaning, summary generation, visualization, and supervised modeling.
- `r/aqi_r_clustering.R` performs unsupervised learning by clustering states based on pollutant profiles and exporting PCA/cluster reports.
- `r/aqi_r_map_dashboard.R` launches an interactive India AQI map with state/city filters and popups for current AQI information.

All three scripts read `app/data/dataset.csv`, and the analysis scripts save outputs in `r/outputs/`.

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
