# Projet 2 — Courbes de survie par statut : Guadeloupe, Martinique, France hexagonale (R / ggplot2)
# Entrée : data/entreprises_survie.csv   Sortie : charts/p2_survie.svg

library(ggplot2)
library(dplyr)

s <- read.csv("data/entreprises_survie.csv", fileEncoding = "UTF-8") |>
  mutate(territoire = recode(territoire, guadeloupe = "Guadeloupe",
                             martinique = "Martinique", france_hexagonale = "France hexagonale"),
         territoire = factor(territoire, c("Guadeloupe", "Martinique", "France hexagonale")),
         statut = factor(statut, c("Ensemble", "Entrepreneurs individuels", "Sociétés")))

print(s |> filter(annee == 5))

# Étiquettes en bout de courbe, écartées d'au moins 3,6 points pour ne pas se chevaucher
ecarter <- function(y, ecart = 3.6) {
  o <- order(y); v <- y[o]
  for (i in seq_along(v)[-1]) v[i] <- max(v[i], v[i - 1] + ecart)
  v <- v - max(0, (max(v) - max(y[o])) / 2)
  y[o] <- v; y
}
fin <- s |> filter(annee == 5) |>
  group_by(statut) |> mutate(y_lab = ecarter(survie * 100)) |> ungroup()

g <- ggplot(s, aes(annee, survie * 100, colour = territoire)) +
  geom_line(linewidth = 1.1) +
  geom_point(size = 2.4) +
  geom_text(data = fin, aes(y = y_lab, label = paste0(round(survie * 100), " %")),
            hjust = 0, nudge_x = 0.25, size = 3.6, colour = "#2a1a1e", show.legend = FALSE) +
  facet_wrap(~statut, nrow = 1) +
  scale_colour_manual(values = c("#b8325f", "#e08a7a", "#a9572f")) +
  scale_x_continuous(breaks = 0:5, expand = expansion(add = c(0.2, 1.3))) +
  scale_y_continuous(limits = c(60, 100), breaks = seq(60, 100, 10),
                     labels = function(x) paste0(x, " %")) +
  labs(x = "Années après la création", y = "Entreprises encore actives", colour = NULL) +
  theme_minimal(base_family = "Inter", base_size = 12) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
        panel.grid.major.y = element_line(colour = "#f3ebe8"),
        panel.spacing.x = unit(1.4, "lines"),
        strip.text = element_text(face = "bold", size = 12.5, colour = "#2a1a1e", hjust = 0),
        axis.text = element_text(colour = "#666666"),
        axis.title = element_text(colour = "#666666", size = 11),
        legend.position = "top", legend.justification = "left",
        plot.background = element_rect(fill = "white", colour = NA))

ggsave("charts/p2_survie.svg", g, width = 10, height = 4.2)
