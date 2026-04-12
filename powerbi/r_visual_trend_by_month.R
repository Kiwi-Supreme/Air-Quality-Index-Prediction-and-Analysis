library(ggplot2)
library(dplyr)

month_levels <- c(
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December"
)

plot_data <- dataset %>%
  mutate(
    selected_year = as.integer(selected_year),
    selected_month = factor(as.character(selected_month), levels = month_levels),
    pollutant_avg = as.numeric(pollutant_avg),
    pollutant_id = as.character(pollutant_id)
  ) %>%
  filter(
    !is.na(selected_year),
    !is.na(selected_month),
    !is.na(pollutant_avg),
    !is.na(pollutant_id)
  ) %>%
  group_by(selected_year, selected_month, pollutant_id) %>%
  summarise(avg_aqi = mean(pollutant_avg), .groups = "drop")

ggplot(plot_data, aes(x = selected_month, y = avg_aqi, color = pollutant_id, group = pollutant_id)) +
  geom_line(linewidth = 1.2) +
  geom_point(size = 2.5) +
  facet_wrap(~ selected_year, scales = "free_x") +
  labs(
    title = "Monthly AQI Trend by Pollutant",
    x = "Month",
    y = "Average AQI",
    color = "Pollutant"
  ) +
  theme_minimal(base_size = 12) +
  theme(
    plot.title = element_text(face = "bold"),
    axis.text.x = element_text(angle = 45, hjust = 1)
  )
