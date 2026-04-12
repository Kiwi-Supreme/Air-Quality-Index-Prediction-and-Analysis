# Air Quality Index Prediction and Analysis

This project presents an end-to-end Air Quality Index (AQI) analytics workflow that combines data processing, machine learning, a Streamlit-based prediction application, R-based analytical workflows, Power BI reporting, GitHub version control practices, and Docker-based application packaging.

The system is designed to demonstrate both technical implementation and project presentation quality. It supports AQI exploration at multiple levels:

- data ingestion and preprocessing
- predictive modelling for AQI-related outputs
- interactive application-based prediction
- R-driven analysis, clustering, and geospatial exploration
- Power BI dashboarding with R visuals and storytelling

## Project Objectives

- Build an AQI-focused data science project using real tabular pollution data.
- Train models that estimate pollutant averages and AQI categories.
- Provide a user-friendly frontend for generating predictions.
- Log generated predictions for reporting and dashboard integration.
- Produce R-based outputs for analysis, visualization, and interactive mapping.
- Integrate project outputs into Power BI for presentation-ready reporting.
- Package the application layer in Docker and prepare it for Docker Hub publication.

## System Overview

The project is organized around four main layers:

1. Data layer
   Uses `app/data/dataset.csv` as the base AQI dataset and stores generated predictions in `app/data/prediction_log.csv`.
2. Application layer
   A Streamlit application collects user input, runs prediction logic, displays results, and stores prediction history.
3. Analytics layer
   R scripts handle API ingestion, summary analysis, clustering, chart generation, and an interactive AQI map dashboard.
4. Reporting layer
   Power BI consumes generated CSV outputs and prediction logs to build dashboards, KPI cards, trend visuals, R visuals, and insight summaries.

## Key Features

- Streamlit web application for AQI-related prediction
- Lightweight login and account creation flow for demonstration
- Prediction logging for auditability and Power BI integration
- Python-based machine learning service using Random Forest models
- R scripts for supervised analysis, clustering, and interactive mapping
- OpenAQ API integration for enrichment and documentation
- Power BI-ready outputs for dashboards and custom R visuals
- Dockerfile for packaging the application components only

## Project Structure

```text
AQI-project-new/
├─ app/
│  ├─ backend/
│  │  ├─ logging_service.py
│  │  ├─ model_service.py
│  │  └─ __init__.py
│  ├─ data/
│  │  ├─ dataset.csv
│  │  ├─ prediction_log.csv
│  │  └─ users.json
│  ├─ frontend/
│  │  └─ streamlit_app.py
│  └─ __init__.py
├─ powerbi/
│  ├─ README.md
│  ├─ insights_summary_template.md
│  ├─ r_visual_category_distribution.R
│  └─ r_visual_trend_by_month.R
├─ r/
│  ├─ aqi_r_analysis.R
│  ├─ aqi_r_api_ingestion.R
│  ├─ aqi_r_clustering.R
│  ├─ aqi_r_map_dashboard.R
│  ├─ outputs/
│  └─ README.md
├─ .dockerignore
├─ .env.example
├─ .gitignore
├─ Dockerfile
├─ requirements.txt
└─ README.md
```

## Technology Stack

- Python
- Streamlit
- pandas
- scikit-learn
- plotly
- R
- ggplot2
- dplyr
- randomForest / rpart
- Shiny
- Leaflet
- Power BI Desktop
- Docker
- Git and GitHub

## Application Workflow

The Streamlit application is the application-facing delivery component of the project.

### What the app does

- accepts prediction inputs such as pollutant type, pollutant range, location, and environmental values
- predicts pollutant average using a regression model
- predicts AQI category using a classification model
- displays output summaries and visual charts
- logs each prediction to `app/data/prediction_log.csv`

### Default login

```text
Username: admin
Password: aqi123
```

Optional overrides can be supplied with:

- `AQI_APP_USERNAME`
- `AQI_APP_PASSWORD`

User-created accounts are stored locally in `app/data/users.json` with SHA-256 password hashes for demonstration purposes.

## Machine Learning Approach

The backend service in [app/backend/model_service.py](C:/Users/SHIVANI/OneDrive/Desktop/Air-Quality-Index-Prediction-and-Analysis/AQI-project-new/app/backend/model_service.py:1) performs:

- dataset cleaning and validation
- feature preparation
- categorical encoding of pollutant identifiers
- Random Forest regression for pollutant average prediction
- Random Forest classification for AQI category prediction

### Core model features

- `pollutant_id`
- `pollutant_min`
- `pollutant_max`
- `pollutant_range`
- `latitude`
- `longitude`
- `temp_c`
- `humidity`
- `wind_speed`

## Setup Instructions

### Python setup

1. Create and activate a virtual environment.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

### Run the Streamlit application

```bash
streamlit run app/frontend/streamlit_app.py
```

The application starts on the default Streamlit port:

```text
http://localhost:8501
```

## Environment Variables

Use `.env.example` as a reference for local configuration.

### Supported variables

- `OPENAQ_API_KEY`
- `AQI_APP_USERNAME`
- `AQI_APP_PASSWORD`

### Important security note

API keys must not be committed to GitHub. Store real secrets in local environment variables or untracked configuration files. The repository includes `.env.example` for documentation only.

## R Workflow

The R layer is used for analytical and reporting tasks required by the project.

### Install R packages

```r
install.packages(c("httr", "jsonlite", "readr", "dplyr", "ggplot2", "randomForest", "shiny", "leaflet", "htmltools"))
```

### Available R scripts

```powershell
Rscript r/aqi_r_api_ingestion.R
Rscript r/aqi_r_analysis.R
Rscript r/aqi_r_clustering.R
Rscript r/aqi_r_map_dashboard.R
```

### Script purposes

- `r/aqi_r_api_ingestion.R`
  Fetches OpenAQ data using an API key, handles pagination, and saves API location and request log outputs.
- `r/aqi_r_analysis.R`
  Cleans the AQI dataset, generates summaries, saves charts, trains R models, and writes a model report.
- `r/aqi_r_clustering.R`
  Performs state-level clustering and exports clustering outputs for interpretation.
- `r/aqi_r_map_dashboard.R`
  Launches a Shiny + Leaflet map dashboard for AQI exploration.

### Generated analytical outputs

Running `Rscript r/aqi_r_analysis.R` creates outputs in `r/outputs/`, including:

- `cleaned_aqi_dataset_r.csv`
- `state_summary_r.csv`
- `pollutant_summary_r.csv`
- `api_enrichment_summary_r.csv`
- `api_provider_summary_r.csv`
- `top_states_r.png`
- `pollutant_average_r.png`
- `r_model_report.txt`

## Power BI Integration

Power BI is used as the reporting and presentation layer for the project.

### Recommended input files for Power BI

- `app/data/prediction_log.csv`
- `r/outputs/cleaned_aqi_dataset_r.csv`
- `r/outputs/state_summary_r.csv`
- `r/outputs/pollutant_summary_r.csv`

### Power BI requirements covered by this project

- key statistics through KPI cards and summary measures
- trend lines using prediction timestamps and month-based summaries
- model prediction reporting through `prediction_log.csv`
- at least two advanced custom visuals using R and `ggplot2`
- storytelling and insight summary using dashboard text elements

### Included Power BI support files

The [powerbi](C:/Users/SHIVANI/OneDrive/Desktop/Air-Quality-Index-Prediction-and-Analysis/AQI-project-new/powerbi/README.md:1) folder contains:

- `r_visual_trend_by_month.R`
- `r_visual_category_distribution.R`
- `insights_summary_template.md`

These scripts are intended to be pasted into Power BI R visuals, not run as standalone report files.

### Suggested dashboard layout

Page 1: Executive Overview

- KPI card for total predictions
- KPI card for average AQI
- KPI card for latest AQI category
- line chart for AQI trend over time
- R visual for monthly AQI trend by pollutant
- slicers for state, pollutant, and year

Page 2: Analytical Insights

- R visual for AQI category distribution by state
- bar chart for top polluted states
- table for recent predictions
- text box for insights and interpretation

## Docker

The project includes a Dockerfile for packaging the application components only.

### Docker scope

Included in the container:

- Streamlit frontend
- Python backend services
- dataset and application files needed to run the app

Excluded from the containerization scope:

- Power BI report layer
- Power BI helper scripts and presentation materials

This separation satisfies the requirement that only the application components should be containerized.

### Build the image

```bash
docker build -t aqi-streamlit-app .
```

### Run the container

```bash
docker run -p 8501:8501 aqi-streamlit-app
```

### Publish to Docker Hub

```bash
docker tag aqi-streamlit-app YOUR_DOCKERHUB_USERNAME/aqi-streamlit-app:v1
docker tag aqi-streamlit-app YOUR_DOCKERHUB_USERNAME/aqi-streamlit-app:latest
docker login
docker push YOUR_DOCKERHUB_USERNAME/aqi-streamlit-app:v1
docker push YOUR_DOCKERHUB_USERNAME/aqi-streamlit-app:latest
```

After publishing, the image can be downloaded with:

```bash
docker pull YOUR_DOCKERHUB_USERNAME/aqi-streamlit-app:latest
```

## GitHub Version Control Expectations

To satisfy the academic project submission requirements, the repository should include:

- at least 10 meaningful commits
- two branches: `main` and `development`
- progress-based commits covering ingestion, EDA, modelling, Power BI integration, and deployment
- a complete README explaining installation, execution, and project structure
- proper exclusion of secrets from GitHub

### Suggested commit progression

- initial project structure
- dataset integration
- backend prediction service
- Streamlit frontend
- prediction logging
- R analysis workflow
- clustering and map dashboard
- Power BI integration assets
- Docker support
- final documentation and cleanup

## Academic Deliverables Mapping

This project supports the required deliverables as follows:

- Data science workflow
  Implemented through cleaning, analysis, modelling, and prediction logging.
- R-based work
  Implemented through analysis, clustering, API ingestion, and interactive mapping.
- Power BI requirement
  Implemented through CSV outputs, prediction log integration, and custom R visuals.
- GitHub requirement
  Supported through branch-based development and documented setup.
- Docker requirement
  Supported through application-only containerization and Docker Hub publication workflow.

## Notes for Demonstration

- Run the Streamlit app to demonstrate live prediction generation.
- Show `prediction_log.csv` updating after each prediction.
- Run the R analysis script before opening Power BI so output tables and charts are available.
- Use Power BI slicers and R visuals to demonstrate interactivity and storytelling.
- Show Docker build and Docker Hub image naming as part of deployment readiness.

## Future Improvements

- add model persistence for faster startup
- add evaluation dashboards inside the application
- add scheduled API ingestion and refresh workflows
- publish a finalized Docker image to Docker Hub
- extend Power BI with DAX-based KPI measures and drill-through pages

## Authors / Submission Note

This repository is prepared as a student academic project submission demonstrating practical integration of data science, visualization, reporting, deployment, and version control workflows in a single AQI-focused system.
