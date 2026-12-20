# Projet 1 — Frise des dépassements de la limite chlordécone (R / ggplot2)
# Entrée : data/chlordecone_depassements.csv (exporté par le script Python)
# Sortie : charts/p1_frise.svg

library(ggplot2)
library(dplyr)

d <- read.csv("data/chlordecone_depassements.csv", encoding = "UTF-8") |>
  mutate(date = as.Date(date),
         commune = sub("Trois-Rivieres", "Trois-Rivières", tools::toTitleCase(tolower(commune))),
         commune = reorder(commune, commune, length))

resume <- d |> count(commune, name = "nb") |> arrange(desc(nb))
print(resume)

g <- ggplot(d, aes(date, commune)) +
  geom_vline(xintercept = as.Date(paste0(2016:2027, "-01-01")),
             colour = "#eadcd8", linewidth = 0.4) +
  geom_point(aes(size = valeur), colour = "#c8406e", alpha = 0.85,
             stroke = 0.8, fill = "#c8406e", shape = 21) +
  geom_text(data = d |> filter(valeur >= 0.5),
            aes(label = paste0(format(valeur, decimal.mark = ","), " µg/L · ", format(date, "%m/%Y"))),
            nudge_y = 0.36, size = 3.4, colour = "#666666") +
  scale_size_area(max_size = 11, limits = c(0, 1.2), breaks = c(0.1, 0.3, 0.6, 1.2),
                  labels = function(x) format(x, decimal.mark = ","),
                  name = "Concentration (µg/L)") +
  scale_x_date(limits = as.Date(c("2015-11-15", "2027-01-01")), expand = expansion(add = 10),
               breaks = as.Date(paste0(2016:2026, "-07-01")), date_labels = "%Y") +
  labs(x = NULL, y = NULL) +
  theme_minimal(base_family = "Inter", base_size = 12) +
  theme(panel.grid = element_blank(),
        axis.text = element_text(colour = "#666666"),
        axis.text.y = element_text(colour = "#191919", size = 12),
        legend.position = "bottom",
        legend.title = element_text(colour = "#666666", size = 10),
        plot.background = element_rect(fill = "white", colour = NA))

ggsave("charts/p1_frise.svg", g, width = 8.4, height = 3.4)
