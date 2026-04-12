# OpenAQ API ingestion workflow in R
#
# Run from the project root after setting your API key:
#   OPENAQ_API_KEY=your_key_here
#   Rscript r/aqi_r_api_ingestion.R
#
# This script demonstrates:
# - API authentication with an API key header
# - Pagination handling
# - JSON response parsing into R data frames
# - Request logging for project documentation

required_packages <- c("httr", "jsonlite", "readr", "dplyr")
missing_packages <- required_packages[!vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)]

if (length(missing_packages) > 0) {
  stop(
    "Install missing R packages first: install.packages(c(",
    paste(sprintf('\"%s\"', missing_packages), collapse = ", "),
    "))",
    call. = FALSE
  )
}

library(httr)
library(jsonlite)
library(readr)
library(dplyr)

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
script_path <- if (length(script_arg) > 0) {
  sub("^--file=", "", script_arg[1])
} else {
  file.path("r", "aqi_r_api_ingestion.R")
}

project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
output_dir <- file.path(project_root, "r", "outputs")
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

api_key <- Sys.getenv("OPENAQ_API_KEY", unset = "")

if (!nzchar(api_key)) {
  stop(
    paste(
      "Missing OPENAQ_API_KEY.",
      "Create an API key in OpenAQ Explorer, then set it in your environment before running this script.",
      "Example on Windows PowerShell: $env:OPENAQ_API_KEY='your_key_here'"
    ),
    call. = FALSE
  )
}

base_url <- "https://api.openaq.org/v3/locations"
country_iso <- "IN"
parameter_ids <- c(2, 3, 4, 5)
page_limit <- 100
max_pages <- 3
request_log_path <- file.path(output_dir, "openaq_api_request_log.csv")
data_output_path <- file.path(output_dir, "openaq_locations_india_api.csv")

fetch_locations_page <- function(page_number) {
  response <- httr::GET(
    url = base_url,
    httr::add_headers(
      "X-API-Key" = api_key,
      "Accept" = "application/json"
    ),
    query = list(
      iso = country_iso,
      parameters_id = paste(parameter_ids, collapse = ","),
      limit = page_limit,
      page = page_number
    )
  )

  response_text <- httr::content(response, as = "text", encoding = "UTF-8")
  status <- httr::status_code(response)

  if (status >= 300) {
    stop(
      sprintf("OpenAQ API request failed on page %s with status %s.\nResponse: %s", page_number, status, response_text),
      call. = FALSE
    )
  }

  parsed <- jsonlite::fromJSON(response_text, flatten = TRUE)

  list(
    status = status,
    response_text = response_text,
    parsed = parsed
  )
}

extract_parameter_names <- function(sensor_column) {
  vapply(
    sensor_column,
    function(sensor_entry) {
      if (is.null(sensor_entry) || length(sensor_entry) == 0) {
        return(NA_character_)
      }

      sensor_frame <- tryCatch(as.data.frame(sensor_entry), error = function(...) NULL)
      if (is.null(sensor_frame) || !"parameter.name" %in% names(sensor_frame)) {
        return(NA_character_)
      }

      paste(unique(sensor_frame[["parameter.name"]]), collapse = ", ")
    },
    character(1)
  )
}

all_results <- list()
request_log <- list()
total_found <- NA_integer_

for (page_number in seq_len(max_pages)) {
  page_payload <- fetch_locations_page(page_number)
  parsed <- page_payload$parsed
  meta <- parsed$meta
  page_results <- parsed$results

  if (is.null(total_found) || is.na(total_found)) {
    total_found <- suppressWarnings(as.integer(meta$found))
  }

  request_log[[length(request_log) + 1]] <- tibble::tibble(
    request_timestamp = format(Sys.time(), "%Y-%m-%d %H:%M:%S"),
    endpoint = base_url,
    page = page_number,
    limit = page_limit,
    iso = country_iso,
    parameters_id = paste(parameter_ids, collapse = ","),
    status_code = page_payload$status,
    records_returned = if (is.null(page_results)) 0 else nrow(page_results),
    total_found = suppressWarnings(as.integer(meta$found))
  )

  if (is.null(page_results) || nrow(page_results) == 0) {
    break
  }

  page_results <- as_tibble(page_results) %>%
    mutate(
      parameter_names = if ("sensors" %in% names(.)) extract_parameter_names(sensors) else NA_character_,
      source_page = page_number,
      fetched_at = format(Sys.time(), "%Y-%m-%d %H:%M:%S")
    ) %>%
    transmute(
      fetched_at,
      source_page,
      location_id = id,
      location_name = name,
      locality = locality,
      timezone = timezone,
      country_code = country.code,
      country_name = country.name,
      owner_name = owner.name,
      provider_name = provider.name,
      is_mobile = isMobile,
      is_monitor = isMonitor,
      latitude = coordinates.latitude,
      longitude = coordinates.longitude,
      parameter_names
    )

  all_results[[length(all_results) + 1]] <- page_results

  if (!is.na(total_found) && page_number * page_limit >= total_found) {
    break
  }
}

request_log_df <- bind_rows(request_log)
api_locations_df <- bind_rows(all_results) %>%
  distinct()

write_csv(request_log_df, request_log_path)
write_csv(api_locations_df, data_output_path)

message("OpenAQ API ingestion completed.")
message("Saved location data to: ", data_output_path)
message("Saved request log to: ", request_log_path)
message("Rows fetched: ", nrow(api_locations_df))
