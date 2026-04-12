library(ggplot2)
library(dplyr)

category_col <- if ("predicted_aqi_category" %in% names(dataset)) {
  "predicted_aqi_category"
} else {
  "aqi_category"
}

plot_data <- dataset %>%
  mutate(
    state = as.character(state),
    aqi_category_value = as.character(.data[[category_col]])
  ) %>%
  filter(
    !is.na(state),
    state != "",
    !is.na(aqi_category_value),
    aqi_category_value != ""
  ) %>%
  count(state, aqi_category_value, name = "records") %>%
  group_by(state) %>%
  mutate(share_pct = 100 * records / sum(records)) %>%
  ungroup()

ggplot(plot_data, aes(x = reorder(state, share_pct, FUN = max), y = share_pct, fill = aqi_category_value)) +
  geom_col(position = "stack", width = 0.78) +
  coord_flip() +
  labs(
    title = "AQI Category Distribution by State",
    x = "State",
    y = "Share of Records (%)",
    fill = "AQI Category"
  ) +
  scale_fill_manual(
    values = c(
      "Good" = "#2a9d8f",
      "Satisfactory" = "#6cc06b",
      "Moderate" = "#f4a261",
      "Poor" = "#f77f00",
      "Very Poor" = "#e76f51",
      "Severe" = "#b00020"
    )
  ) +
  theme_minimal(base_size = 12) +
  theme(plot.title = element_text(face = "bold"))
