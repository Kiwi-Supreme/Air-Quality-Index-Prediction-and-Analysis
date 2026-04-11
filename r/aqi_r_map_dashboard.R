# Interactive AQI map dashboard in R
#
# Run from the project root:
#   Rscript r/aqi_r_map_dashboard.R
#
# This script launches a Shiny app with state/city/pollutant filters on the
# left and an India-centered Leaflet map with AQI popups on the right.

required_packages <- c("shiny", "leaflet", "readr", "dplyr", "htmltools")
missing_packages <- required_packages[!vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)]

if (length(missing_packages) > 0) {
  stop(
    "Install missing R packages first: install.packages(c(",
    paste(sprintf('"%s"', missing_packages), collapse = ", "),
    "))",
    call. = FALSE
  )
}

library(shiny)
library(leaflet)
library(readr)
library(dplyr)
library(htmltools)

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
script_path <- if (length(script_arg) > 0) {
  sub("^--file=", "", script_arg[1])
} else {
  file.path("r", "aqi_r_map_dashboard.R")
}

project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
dataset_path <- file.path(project_root, "app", "data", "dataset.csv")

classify_aqi_category <- function(value) {
  dplyr::case_when(
    value <= 50 ~ "Good",
    value <= 100 ~ "Satisfactory",
    value <= 200 ~ "Moderate",
    value <= 300 ~ "Poor",
    value <= 400 ~ "Very Poor",
    TRUE ~ "Severe"
  )
}

prettify_name <- function(value) {
  gsub("_", " ", value)
}

popup_template <- function(row) {
  as.character(
    tags$div(
      style = "min-width:240px;padding:4px 6px;",
      tags$h4(style = "margin:0 0 8px 0;color:#1f3d5a;", prettify_name(row$city)),
      tags$p(style = "margin:0 0 8px 0;color:#5f7182;font-size:12px;", row$station),
      tags$table(
        style = "width:100%;font-size:13px;border-collapse:collapse;",
        tags$tr(tags$td(tags$b("State")), tags$td(prettify_name(row$state))),
        tags$tr(tags$td(tags$b("Pollutant")), tags$td(row$pollutant_id)),
        tags$tr(tags$td(tags$b("Current AQI")), tags$td(round(row$pollutant_avg, 2))),
        tags$tr(tags$td(tags$b("Category")), tags$td(row$aqi_category)),
        tags$tr(tags$td(tags$b("Range")), tags$td(paste0(round(row$pollutant_min, 2), " - ", round(row$pollutant_max, 2)))),
        tags$tr(tags$td(tags$b("Updated")), tags$td(row$last_update))
      )
    )
  )
}

aqi_raw <- read_csv(dataset_path, show_col_types = FALSE)

aqi_map_data <- aqi_raw %>%
  mutate(
    state = trimws(as.character(state)),
    city = trimws(as.character(city)),
    station = trimws(as.character(station)),
    last_update = trimws(as.character(last_update)),
    last_update_dt = as.POSIXct(last_update, format = "%d-%m-%Y %H:%M:%S", tz = "Asia/Kolkata"),
    pollutant_id = toupper(trimws(as.character(pollutant_id))),
    pollutant_min = as.numeric(pollutant_min),
    pollutant_max = as.numeric(pollutant_max),
    pollutant_avg = as.numeric(pollutant_avg),
    latitude = as.numeric(latitude),
    longitude = as.numeric(longitude),
    aqi_category = classify_aqi_category(pollutant_avg)
  ) %>%
  filter(
    !is.na(state),
    state != "",
    !is.na(city),
    city != "",
    !is.na(station),
    station != "",
    !is.na(pollutant_id),
    pollutant_id != "",
    !is.na(latitude),
    !is.na(longitude),
    !is.na(pollutant_avg),
    !is.na(pollutant_min),
    !is.na(pollutant_max),
    pollutant_max >= pollutant_min,
    pollutant_avg >= pollutant_min,
    pollutant_avg <= pollutant_max
  ) %>%
  distinct()

state_choices <- c("All States", sort(unique(aqi_map_data$state)))
pollutant_choices <- c("All Pollutants", sort(unique(aqi_map_data$pollutant_id)))

aqi_palette <- colorFactor(
  palette = c(
    "Good" = "#2a9d8f",
    "Satisfactory" = "#7cc96f",
    "Moderate" = "#f4a261",
    "Poor" = "#f77f00",
    "Very Poor" = "#e76f51",
    "Severe" = "#b00020"
  ),
  domain = c("Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe")
)

ui <- fluidPage(
  tags$head(
    tags$style(HTML("
      body {
        background: linear-gradient(180deg, #eef3f7 0%, #f7fafc 100%);
        font-family: 'Segoe UI', sans-serif;
      }
      .page-shell {
        padding: 18px;
      }
      .app-title {
        background: linear-gradient(135deg, #21496d, #2f6f99);
        color: white;
        border-radius: 22px;
        padding: 18px 22px;
        margin-bottom: 16px;
        box-shadow: 0 16px 30px rgba(33, 73, 109, 0.18);
      }
      .panel-card {
        background: white;
        border-radius: 22px;
        padding: 18px;
        box-shadow: 0 14px 30px rgba(31, 61, 90, 0.10);
        border: 1px solid rgba(33, 73, 109, 0.08);
        min-height: 740px;
      }
      .filter-head {
        font-size: 26px;
        font-weight: 700;
        color: #1f3d5a;
        margin-bottom: 4px;
      }
      .filter-copy {
        color: #61758a;
        margin-bottom: 16px;
      }
      .summary-chip {
        background: #f4f9fc;
        border: 1px solid #d7e7f1;
        border-radius: 16px;
        padding: 12px 14px;
        margin-top: 10px;
      }
      .summary-label {
        font-size: 12px;
        color: #61758a;
        text-transform: uppercase;
        letter-spacing: 0.06em;
      }
      .summary-value {
        font-size: 24px;
        font-weight: 700;
        color: #1f3d5a;
      }
      .leaflet-card {
        background: white;
        border-radius: 22px;
        padding: 12px;
        box-shadow: 0 14px 30px rgba(31, 61, 90, 0.10);
        border: 1px solid rgba(33, 73, 109, 0.08);
      }
      .leaflet-popup-content-wrapper {
        border-radius: 16px;
      }
    "))
  ),
  div(
    class = "page-shell",
    div(
      class = "app-title",
      h2("India AQI Interactive Map", style = "margin:0;"),
      p("Filter by state, city, and pollutant, then click a marker to view AQI details.", style = "margin:6px 0 0 0;color:rgba(255,255,255,0.84);")
    ),
    fluidRow(
      column(
        width = 4,
        div(
          class = "panel-card",
          div(class = "filter-head", "Filter Locations"),
          div(class = "filter-copy", "Use the dropdowns to focus on a state, city, or pollutant."),
          selectInput("state", "State", choices = state_choices, selected = "All States"),
          uiOutput("city_ui"),
          selectInput("pollutant", "Pollutant", choices = pollutant_choices, selected = "All Pollutants"),
          div(class = "summary-chip", div(class = "summary-label", "Visible Locations"), div(class = "summary-value", textOutput("location_count", inline = TRUE))),
          div(class = "summary-chip", div(class = "summary-label", "Average AQI"), div(class = "summary-value", textOutput("avg_aqi", inline = TRUE))),
          div(class = "summary-chip", div(class = "summary-label", "Dominant Category"), div(class = "summary-value", textOutput("dominant_category", inline = TRUE))),
          div(class = "summary-chip", div(class = "summary-label", "Latest Update"), div(style = "font-size:18px;font-weight:600;color:#1f3d5a;", textOutput("latest_update", inline = TRUE)))
        )
      ),
      column(
        width = 8,
        div(
          class = "leaflet-card",
          leafletOutput("aqi_map", height = "740px")
        )
      )
    )
  )
)

server <- function(input, output, session) {
  observe({
    city_choices <- if (identical(input$state, "All States")) {
      sort(unique(aqi_map_data$city))
    } else {
      aqi_map_data %>%
        filter(state == input$state) %>%
        pull(city) %>%
        unique() %>%
        sort()
    }

    output$city_ui <- renderUI({
      selectInput("city", "City", choices = c("All Cities", city_choices), selected = "All Cities")
    })
  })

  filtered_data <- reactive({
    filtered <- aqi_map_data

    if (!identical(input$state, "All States")) {
      filtered <- filtered %>% filter(state == input$state)
    }

    if (!is.null(input$city) && !identical(input$city, "All Cities")) {
      filtered <- filtered %>% filter(city == input$city)
    }

    if (!identical(input$pollutant, "All Pollutants")) {
      filtered <- filtered %>% filter(pollutant_id == input$pollutant)
    }

    filtered
  })

  output$location_count <- renderText({
    nrow(filtered_data())
  })

  output$avg_aqi <- renderText({
    filtered <- filtered_data()
    if (nrow(filtered) == 0) {
      return("No data")
    }
    round(mean(filtered$pollutant_avg), 2)
  })

  output$dominant_category <- renderText({
    filtered <- filtered_data()
    if (nrow(filtered) == 0) {
      return("No data")
    }
    names(sort(table(filtered$aqi_category), decreasing = TRUE))[1]
  })

  output$latest_update <- renderText({
    filtered <- filtered_data()
    if (nrow(filtered) == 0) {
      return("No data")
    }
    latest <- suppressWarnings(max(filtered$last_update_dt, na.rm = TRUE))
    if (is.infinite(latest)) {
      return("No data")
    }
    format(latest, "%d-%m-%Y %H:%M:%S")
  })

  output$aqi_map <- renderLeaflet({
    leaflet() %>%
      addProviderTiles(providers$CartoDB.Positron) %>%
      setView(lng = 78.9629, lat = 22.5937, zoom = 4)
  })

  observe({
    filtered <- filtered_data()
    proxy <- leafletProxy("aqi_map")
    proxy %>% clearMarkers() %>% clearMarkerClusters() %>% clearControls()

    if (nrow(filtered) == 0) {
      return()
    }

    filtered$popup_html <- vapply(seq_len(nrow(filtered)), function(i) popup_template(filtered[i, ]), character(1))

    proxy %>%
      addCircleMarkers(
        data = filtered,
        lng = ~longitude,
        lat = ~latitude,
        radius = ~pmax(8, pmin(18, pollutant_avg / 12)),
        stroke = TRUE,
        weight = 1.2,
        color = "#ffffff",
        fillColor = ~aqi_palette(aqi_category),
        fillOpacity = 0.88,
        popup = ~popup_html,
        clusterOptions = markerClusterOptions()
      ) %>%
      addLegend(
        "bottomright",
        pal = aqi_palette,
        values = filtered$aqi_category,
        title = "AQI Category",
        opacity = 0.9
      )

    if (nrow(filtered) == 1) {
      proxy %>% setView(lng = filtered$longitude[1], lat = filtered$latitude[1], zoom = 9)
    } else {
      proxy %>% fitBounds(
        lng1 = min(filtered$longitude),
        lat1 = min(filtered$latitude),
        lng2 = max(filtered$longitude),
        lat2 = max(filtered$latitude)
      )
    }
  })
}

shinyApp(ui = ui, server = server)
