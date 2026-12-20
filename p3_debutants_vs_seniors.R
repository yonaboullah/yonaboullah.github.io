# Projet 3 — Outils demandés aux débutants vs aux profils 5 ans et + (R / ggplot2)
# Entrée : data/offres_outils_par_niveau.csv   Sortie : charts/p3_niveaux.svg

library(ggplot2)
library(dplyr)
library(tidyr)

o <- read.csv("data/offres_outils_par_niveau.csv", encoding = "UTF-8") |>
  filter(niveau %in% c("Débutant accepté", "5 ans et +"),
         outil %in% c("SQL", "Power BI", "Python", "Excel", "Tableau", "Statistiques", "Anglais", "R")) |>
  mutate(part = 100 * nb / n_offres)

large <- o |> select(outil, niveau, part) |> pivot_wider(names_from = niveau, values_from = part)
print(large)

ordre <- large |> arrange(`Débutant accepté`) |> pull(outil)
o$outil <- factor(o$outil, ordre)

g <- ggplot(o, aes(part, outil)) +
  geom_line(aes(group = outil), colour = "#ddd3ce", linewidth = 1.6) +
  geom_point(aes(colour = niveau), size = 3.6) +
  geom_text(data = o |> filter(niveau == "Débutant accepté"),
            aes(label = paste0(round(part), " %")), nudge_y = 0.33, size = 3.3, colour = "#666666") +
  scale_colour_manual(values = c("Débutant accepté" = "#c8406e", "5 ans et +" = "#b5633a"),
                      breaks = c("Débutant accepté", "5 ans et +"), name = NULL) +
  scale_x_continuous(limits = c(0, 70), labels = function(x) paste0(x, " %")) +
  labs(x = "Part des offres qui citent l'outil", y = NULL) +
  theme_minimal(base_family = "Inter", base_size = 12) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
        panel.grid.major.x = element_line(colour = "#f3ebe8"),
        axis.text = element_text(colour = "#666666"),
        axis.text.y = element_text(colour = "#191919"),
        axis.title.x = element_text(colour = "#666666", size = 10),
        legend.position = "top", legend.justification = "left",
        plot.background = element_rect(fill = "white", colour = NA))

ggsave("charts/p3_niveaux.svg", g, width = 8, height = 4.2)
