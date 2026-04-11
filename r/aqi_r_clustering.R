# AQI clustering and segmentation analysis in R
#
# Run from the project root:
#   Rscript r/aqi_r_clustering.R
#
# This script creates a state-level pollutant profile, applies k-means
# clustering, exports cluster summaries, and saves PCA/heatmap visuals.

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

script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
script_path <- if (length(script_arg) > 0) {
  sub("^--file=", "", script_arg[1])
} else {
  file.path("r", "aqi_r_clustering.R")
}

project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
dataset_path <- file.path(project_root, "app", "data", "dataset.csv")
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
    state = trimws(as.character(state)),
    pollutant_range = pollutant_max - pollutant_min,
    aqi_category = classify_aqi_category(pollutant_avg)
  ) %>%
  filter(
    !is.na(state),
    state != "",
    !is.na(pollutant_id),
    pollutant_id != "",
    !is.na(pollutant_avg),
    !is.na(pollutant_min),
    !is.na(pollutant_max),
    pollutant_min >= 0,
    pollutant_max >= pollutant_min,
    pollutant_avg >= pollutant_min,
    pollutant_avg <= pollutant_max
  ) %>%
  distinct()

state_pollutant_profile <- aqi_clean %>%
  group_by(state, pollutant_id) %>%
  summarise(
    mean_pollutant = round(mean(pollutant_avg), 2),
    pollutant_sd = round(sd(pollutant_avg), 2),
    records = n(),
    .groups = "drop"
  )

state_summary <- aqi_clean %>%
  group_by(state) %>%
  summarise(
    total_records = n(),
    overall_mean_pollutant = round(mean(pollutant_avg), 2),
    avg_pollutant_range = round(mean(pollutant_range), 2),
    dominant_aqi_category = names(sort(table(aqi_category), decreasing = TRUE))[1],
    .groups = "drop"
  )

state_profile_wide <- reshape(
  as.data.frame(state_pollutant_profile[, c("state", "pollutant_id", "mean_pollutant")]),
  idvar = "state",
  timevar = "pollutant_id",
  direction = "wide"
)

if (nrow(state_profile_wide) < 2) {
  stop("At least two states are required for clustering.", call. = FALSE)
}

feature_cols <- setdiff(names(state_profile_wide), "state")

for (col in feature_cols) {
  missing_idx <- is.na(state_profile_wide[[col]])
  if (any(missing_idx)) {
    state_profile_wide[[col]][missing_idx] <- median(state_profile_wide[[col]], na.rm = TRUE)
  }
}

cluster_input <- state_profile_wide[, feature_cols, drop = FALSE]
cluster_input_scaled <- scale(cluster_input)

cluster_count <- max(2, min(4, nrow(state_profile_wide) - 1))

set.seed(42)
state_clusters <- kmeans(cluster_input_scaled, centers = cluster_count, nstart = 25)

clustered_states <- state_profile_wide %>%
  mutate(cluster = paste0("Cluster ", state_clusters$cluster)) %>%
  left_join(state_summary, by = "state") %>%
  arrange(cluster, desc(overall_mean_pollutant))

cluster_profiles <- clustered_states %>%
  group_by(cluster) %>%
  summarise(
    states_in_cluster = n(),
    overall_mean_pollutant = round(mean(overall_mean_pollutant), 2),
    avg_pollutant_range = round(mean(avg_pollutant_range), 2),
    across(all_of(feature_cols), ~ round(mean(.x, na.rm = TRUE), 2)),
    .groups = "drop"
  ) %>%
  arrange(cluster)

dominant_category_by_cluster <- clustered_states %>%
  group_by(cluster, dominant_aqi_category) %>%
  summarise(states = n(), .groups = "drop") %>%
  group_by(cluster) %>%
  slice_max(order_by = states, n = 1, with_ties = FALSE) %>%
  ungroup()

cluster_summary <- cluster_profiles %>%
  left_join(
    dominant_category_by_cluster %>%
      select(cluster, dominant_cluster_category = dominant_aqi_category),
    by = "cluster"
  )

state_cluster_counts <- clustered_states %>%
  count(cluster, dominant_aqi_category, name = "states") %>%
  arrange(cluster, desc(states))

pca_model <- prcomp(cluster_input_scaled)
pca_scores <- as.data.frame(pca_model$x[, 1:2])
names(pca_scores) <- c("PC1", "PC2")

pca_scores <- bind_cols(
  clustered_states %>% select(state, cluster, overall_mean_pollutant),
  pca_scores
)

explained_variance <- summary(pca_model)$importance[2, 1:2] * 100

cluster_profile_long <- stack(cluster_profiles[, feature_cols, drop = FALSE])
cluster_profile_long$cluster <- rep(cluster_profiles$cluster, times = length(feature_cols))
names(cluster_profile_long) <- c("mean_value", "pollutant", "cluster")
cluster_profile_long$pollutant <- sub("^mean_pollutant\\.", "", cluster_profile_long$pollutant)

write_csv(state_pollutant_profile, file.path(output_dir, "state_pollutant_profile_r.csv"))
write_csv(clustered_states, file.path(output_dir, "state_cluster_assignments_r.csv"))
write_csv(cluster_summary, file.path(output_dir, "cluster_summary_r.csv"))
write_csv(state_cluster_counts, file.path(output_dir, "state_cluster_counts_r.csv"))

pca_plot <- ggplot(
  pca_scores,
  aes(x = PC1, y = PC2, color = cluster, size = overall_mean_pollutant, label = state)
) +
  geom_point(alpha = 0.85) +
  geom_text(vjust = -0.8, size = 3, check_overlap = TRUE, show.legend = FALSE) +
  labs(
    title = "State-Level AQI Clusters Using PCA Projection",
    x = paste0("PC1 (", round(explained_variance[1], 1), "% variance)"),
    y = paste0("PC2 (", round(explained_variance[2], 1), "% variance)"),
    color = "Cluster",
    size = "Overall mean pollutant"
  ) +
  theme_minimal(base_size = 12)

heatmap_plot <- ggplot(
  cluster_profile_long,
  aes(x = pollutant, y = cluster, fill = mean_value)
) +
  geom_tile(color = "white") +
  geom_text(aes(label = round(mean_value, 1)), size = 3) +
  scale_fill_gradient(low = "#d9f0a3", high = "#b30000") +
  labs(
    title = "Average Pollutant Profile by Cluster",
    x = "Pollutant",
    y = "Cluster",
    fill = "Mean level"
  ) +
  theme_minimal(base_size = 12)

ggsave(file.path(output_dir, "state_clusters_pca_r.png"), pca_plot, width = 10, height = 6, dpi = 150)
ggsave(file.path(output_dir, "cluster_pollutant_heatmap_r.png"), heatmap_plot, width = 9, height = 5, dpi = 150)

sink(file.path(output_dir, "r_clustering_report.txt"))
cat("AQI R Clustering and Segmentation Report\n")
cat("=======================================\n\n")
cat("Clean records:", nrow(aqi_clean), "\n")
cat("States clustered:", nrow(clustered_states), "\n")
cat("Pollutant features:", length(feature_cols), "\n")
cat("K-means clusters used:", cluster_count, "\n\n")
cat("Cluster Sizes\n")
print(table(clustered_states$cluster))
cat("\nCluster Summary\n")
print(cluster_summary)
cat("\nState Assignments\n")
print(clustered_states[, c("state", "cluster", "overall_mean_pollutant", "dominant_aqi_category")])
sink()

message("R clustering analysis completed. Outputs saved in: ", output_dir)
