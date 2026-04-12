# Air Quality Index analysis and prediction in R
#
# Run from the project root:
#   Rscript r/aqi_r_analysis.R
#
# This script creates cleaned AQI data, summary CSV files, charts, and a
# Random Forest model report using the same dataset as the Streamlit app.

required_packages <- c("readr", "dplyr", "ggplot2")
missing_packages <- required_packages[!vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)]

if (length(missing_packages) > 0) {
  stop(
    "Install missing R packages first: install.packages(c(",
    paste(sprintf('"%s"', missing_packages), collapse = ", "),
    "))",
    call. = FALSE
  )
}

library(readr)
library(dplyr)
library(ggplot2)

has_random_forest <- requireNamespace("randomForest", quietly = TRUE)
has_rpart <- requireNamespace("rpart", quietly = TRUE)

if (!has_random_forest && !has_rpart) {
  stop(
    "Install either randomForest or rpart first: install.packages('randomForest')",
    call. = FALSE
  )
}

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
script_path <- if (length(script_arg) > 0) {
  sub("^--file=", "", script_arg[1])
} else {
  file.path("r", "aqi_r_analysis.R")
}

project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
dataset_path <- file.path(project_root, "app", "data", "dataset.csv")
api_locations_path <- file.path(project_root, "r", "outputs", "openaq_locations_india_api.csv")
output_dir <- file.path(project_root, "r", "outputs")

dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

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

aqi_raw <- read_csv(dataset_path, show_col_types = FALSE)

aqi_clean <- aqi_raw %>%
  mutate(
    pollutant_min = as.numeric(pollutant_min),
    pollutant_max = as.numeric(pollutant_max),
    pollutant_avg = as.numeric(pollutant_avg),
    latitude = as.numeric(latitude),
    longitude = as.numeric(longitude),
    pollutant_id = toupper(trimws(as.character(pollutant_id))),
    pollutant_range = pollutant_max - pollutant_min,
    aqi_category = classify_aqi_category(pollutant_avg)
  ) %>%
  filter(
    !is.na(pollutant_id),
    !is.na(pollutant_min),
    !is.na(pollutant_max),
    !is.na(pollutant_avg),
    !is.na(latitude),
    !is.na(longitude),
    pollutant_min >= 0,
    pollutant_max >= pollutant_min,
    pollutant_avg >= pollutant_min,
    pollutant_avg <= pollutant_max
  ) %>%
  distinct()

api_enrichment_used <- file.exists(api_locations_path)

if (api_enrichment_used) {
  api_locations <- read_csv(api_locations_path, show_col_types = FALSE) %>%
    mutate(
      latitude = as.numeric(latitude),
      longitude = as.numeric(longitude),
      api_lat_round = round(latitude, 3),
      api_lon_round = round(longitude, 3)
    ) %>%
    filter(!is.na(api_lat_round), !is.na(api_lon_round)) %>%
    distinct(api_lat_round, api_lon_round, .keep_all = TRUE) %>%
    select(
      api_lat_round,
      api_lon_round,
      api_location_name = location_name,
      api_provider_name = provider_name,
      api_owner_name = owner_name,
      api_parameter_names = parameter_names
    )

  aqi_clean <- aqi_clean %>%
    mutate(
      api_lat_round = round(latitude, 3),
      api_lon_round = round(longitude, 3)
    ) %>%
    left_join(api_locations, by = c("api_lat_round", "api_lon_round")) %>%
    mutate(
      api_match_found = !is.na(api_location_name)
    )
} else {
  aqi_clean <- aqi_clean %>%
    mutate(
      api_location_name = NA_character_,
      api_provider_name = NA_character_,
      api_owner_name = NA_character_,
      api_parameter_names = NA_character_,
      api_match_found = FALSE
    )
}

set.seed(42)
aqi_model_data <- aqi_clean %>%
  mutate(
    temp_c = ifelse(is.na(temp_c), round(runif(n(), 15, 42), 2), as.numeric(temp_c)),
    humidity = ifelse(is.na(humidity), round(runif(n(), 20, 95), 2), as.numeric(humidity)),
    wind_speed = ifelse(is.na(wind_speed), round(runif(n(), 0.5, 12), 2), as.numeric(wind_speed)),
    aqi_category = factor(
      aqi_category,
      levels = c("Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe")
    )
  )

pollutant_summary <- aqi_model_data %>%
  group_by(pollutant_id) %>%
  summarise(
    records = n(),
    mean_pollutant = round(mean(pollutant_avg), 2),
    median_pollutant = round(median(pollutant_avg), 2),
    min_pollutant = round(min(pollutant_avg), 2),
    max_pollutant = round(max(pollutant_avg), 2),
    .groups = "drop"
  ) %>%
  arrange(desc(mean_pollutant))

state_summary <- aqi_model_data %>%
  group_by(state) %>%
  summarise(
    records = n(),
    mean_pollutant = round(mean(pollutant_avg), 2),
    main_category = names(sort(table(aqi_category), decreasing = TRUE))[1],
    .groups = "drop"
  ) %>%
  arrange(desc(mean_pollutant))

api_enrichment_summary <- aqi_model_data %>%
  summarise(
    total_records = n(),
    api_matches = sum(api_match_found, na.rm = TRUE),
    api_match_rate = round(100 * mean(api_match_found, na.rm = TRUE), 2),
    api_providers = n_distinct(api_provider_name[!is.na(api_provider_name)]),
    api_locations = n_distinct(api_location_name[!is.na(api_location_name)])
  )

api_provider_summary <- aqi_model_data %>%
  filter(api_match_found, !is.na(api_provider_name), api_provider_name != "") %>%
  count(api_provider_name, sort = TRUE, name = "matched_records")

write_csv(aqi_model_data, file.path(output_dir, "cleaned_aqi_dataset_r.csv"))
write_csv(pollutant_summary, file.path(output_dir, "pollutant_summary_r.csv"))
write_csv(state_summary, file.path(output_dir, "state_summary_r.csv"))
write_csv(api_enrichment_summary, file.path(output_dir, "api_enrichment_summary_r.csv"))

if (nrow(api_provider_summary) > 0) {
  write_csv(api_provider_summary, file.path(output_dir, "api_provider_summary_r.csv"))
}

top_states_plot <- state_summary %>%
  slice_head(n = 10) %>%
  ggplot(aes(x = reorder(state, mean_pollutant), y = mean_pollutant, fill = main_category)) +
  geom_col(width = 0.72) +
  coord_flip() +
  labs(
    title = "Top 10 States by Average Pollutant Level",
    x = "State",
    y = "Average pollutant concentration",
    fill = "Main AQI category"
  ) +
  theme_minimal(base_size = 12)

pollutant_plot <- pollutant_summary %>%
  ggplot(aes(x = reorder(pollutant_id, mean_pollutant), y = mean_pollutant, fill = pollutant_id)) +
  geom_col(width = 0.72, show.legend = FALSE) +
  coord_flip() +
  labs(
    title = "Average Pollutant Concentration by Pollutant Type",
    x = "Pollutant",
    y = "Average concentration"
  ) +
  theme_minimal(base_size = 12)

ggsave(file.path(output_dir, "top_states_r.png"), top_states_plot, width = 9, height = 5, dpi = 150)
ggsave(file.path(output_dir, "pollutant_average_r.png"), pollutant_plot, width = 9, height = 5, dpi = 150)

model_frame <- aqi_model_data %>%
  select(
    pollutant_avg,
    aqi_category,
    pollutant_id,
    pollutant_min,
    pollutant_max,
    pollutant_range,
    latitude,
    longitude,
    temp_c,
    humidity,
    wind_speed
  ) %>%
  na.omit()

set.seed(42)
train_index <- sample(seq_len(nrow(model_frame)), size = floor(0.8 * nrow(model_frame)))
train_data <- model_frame[train_index, ]
test_data <- model_frame[-train_index, ]

model_formula <- pollutant_avg ~ pollutant_id + pollutant_min + pollutant_max + pollutant_range +
  latitude + longitude + temp_c + humidity + wind_speed

category_formula <- aqi_category ~ pollutant_id + pollutant_min + pollutant_max + pollutant_range +
  latitude + longitude + temp_c + humidity + wind_speed

if (has_random_forest) {
  regression_model <- randomForest::randomForest(
    model_formula,
    data = train_data,
    ntree = 200,
    importance = TRUE
  )

  classification_model <- randomForest::randomForest(
    category_formula,
    data = train_data,
    ntree = 200,
    importance = TRUE
  )

  model_name <- "Random Forest"
  regression_importance <- randomForest::importance(regression_model)
  classification_importance <- randomForest::importance(classification_model)
} else {
  regression_model <- rpart::rpart(
    model_formula,
    data = train_data,
    method = "anova"
  )

  classification_model <- rpart::rpart(
    category_formula,
    data = train_data,
    method = "class"
  )

  model_name <- "Decision Tree fallback with rpart"
  regression_importance <- regression_model$variable.importance
  classification_importance <- classification_model$variable.importance
}

regression_predictions <- predict(regression_model, newdata = test_data)
rmse <- sqrt(mean((test_data$pollutant_avg - regression_predictions)^2))
mae <- mean(abs(test_data$pollutant_avg - regression_predictions))

classification_predictions <- predict(classification_model, newdata = test_data, type = "class")
accuracy <- mean(classification_predictions == test_data$aqi_category)
confusion_matrix <- table(
  Actual = test_data$aqi_category,
  Predicted = classification_predictions
)

sink(file.path(output_dir, "r_model_report.txt"))
cat("AQI R Analysis and Prediction Report\n")
cat("====================================\n\n")
cat("Clean records:", nrow(aqi_model_data), "\n")
cat("Training rows:", nrow(train_data), "\n")
cat("Testing rows:", nrow(test_data), "\n\n")
cat("API Enrichment Used:", ifelse(api_enrichment_used, "Yes", "No"), "\n")
cat("API Matched Records:", api_enrichment_summary$api_matches, "\n")
cat("API Match Rate (%):", api_enrichment_summary$api_match_rate, "\n")
cat("Matched API Providers:", api_enrichment_summary$api_providers, "\n")
cat("Matched API Locations:", api_enrichment_summary$api_locations, "\n\n")
cat(model_name, "Regression\n")
cat("RMSE:", round(rmse, 3), "\n")
cat("MAE:", round(mae, 3), "\n\n")
cat("Regression Feature Importance\n")
print(regression_importance)
cat("\n", model_name, " Classification\n", sep = "")
cat("Accuracy:", round(accuracy, 3), "\n\n")
cat("Confusion Matrix\n")
print(confusion_matrix)
cat("\nClassification Feature Importance\n")
print(classification_importance)
if (nrow(api_provider_summary) > 0) {
  cat("\nAPI Provider Match Summary\n")
  print(api_provider_summary)
}
sink()

message("R analysis completed. Outputs saved in: ", output_dir)
