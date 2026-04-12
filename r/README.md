# R Analysis Workflow

This folder now contains four R workflows for the AQI project requirement.

## Script 0: API ingestion

File: `r/aqi_r_api_ingestion.R`

- Uses `httr` and `jsonlite` to call the OpenAQ API
- Authenticates requests with an API key passed through `OPENAQ_API_KEY`
- Handles pagination with `limit` and `page`
- Converts JSON responses into an R data frame
- Exports fetched API data and a request log to `r/outputs/`

## Script 1: Predictive analysis

File: `r/aqi_r_analysis.R`

- Reads `app/data/dataset.csv`
- Cleans numeric pollutant and location columns
- Creates AQI categories using standard AQI ranges
- Generates pollutant and state summary CSV files
- Saves charts as PNG files
- Trains Random Forest regression and classification models in R
- Writes a model report with RMSE, MAE, accuracy, confusion matrix, and feature importance

## Script 2: Clustering and segmentation

File: `r/aqi_r_clustering.R`

- Builds state-level pollutant profiles from the AQI dataset
- Applies k-means clustering to group states with similar pollution patterns
- Exports cluster assignments and cluster summary CSV files
- Saves a PCA cluster plot and pollutant heatmap as PNG files
- Writes a clustering report for project documentation

## Script 3: Interactive AQI map dashboard

File: `r/aqi_r_map_dashboard.R`

- Launches an interactive Shiny dashboard
- Provides state, city, and pollutant dropdown filters
- Displays an India-centered Leaflet map on the right side
- Shows clickable popups with city, station, AQI, category, range, and update time
- Helps demonstrate location-based AQI exploration for the project viva/demo

## How to run

Install R packages once:

```r
install.packages(c("httr", "jsonlite", "readr", "dplyr", "ggplot2", "randomForest", "shiny", "leaflet", "htmltools"))
```

Run from the project root:

```powershell
$env:OPENAQ_API_KEY="your_key_here"
Rscript r/aqi_r_api_ingestion.R
Rscript r/aqi_r_analysis.R
Rscript r/aqi_r_clustering.R
Rscript r/aqi_r_map_dashboard.R
```

Outputs are saved in:

```text
r/outputs/
```
