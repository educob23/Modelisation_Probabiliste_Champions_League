"""
exemple_probabilites_victoire.py
---------------------------------
Calcule les probabilités de victoire depuis les quarts de finale et les
demi-finales à l'aide du modèle de Bradley-Terry, calibré avec les
coefficients UEFA de la saison 2023-24 (étude de cas du projet).

Lancer avec :
    python -m examples.exemple_probabilites_victoire
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import (
    Equipe,
    proba_victoire_quarts,
    proba_victoire_demies,
    afficher_probabilites,
)

# ---------------------------------------------------------------------------
# Équipes avec coefficients UEFA (saison 2023-24, valeurs approx.)
# ---------------------------------------------------------------------------
PSG        = Equipe("PSG",                1, "B", "Fra", indice=116)
RealMadrid = Equipe("Real Madrid",        2, "C", "Esp", indice=130)
BVB        = Equipe("Borussia Dortmund",  2, "A", "All", indice=92)
Bayern     = Equipe("Bayern Munich",      1, "D", "All", indice=143)
ManCity    = Equipe("Manchester City",    1, "C", "Ang", indice=148)
Atletico   = Equipe("Atletico de Madrid", 2, "C", "Esp", indice=89)
Barcelone  = Equipe("Barcelone",          2, "E", "Esp", indice=91)
Arsenal    = Equipe("Arsenal",            1, "E", "Ang", indice=72)

# Configuration des quarts de finale (étude de cas du projet)
configuration_quarts = {
    PSG:       Barcelone,
    RealMadrid: ManCity,
    Atletico:  BVB,
    Bayern:    Arsenal,
}

print("=" * 60)
print("PROBABILITÉS DE VICTOIRE — QUARTS DE FINALE")
print("=" * 60)
afficher_probabilites(configuration_quarts, stade="quarts")

# ---------------------------------------------------------------------------
# Exemple de demi-finales (PSG, Real Madrid, BVB, Bayern)
# ---------------------------------------------------------------------------
configuration_demies = {
    PSG:       BVB,
    RealMadrid: Bayern,
}

print("\n" + "=" * 60)
print("PROBABILITÉS DE VICTOIRE — DEMI-FINALES")
print("=" * 60)
afficher_probabilites(configuration_demies, stade="demies")

# ---------------------------------------------------------------------------
# Comparaison avec une source externe (BeSoccer)
# ---------------------------------------------------------------------------
print("""
Source de référence (BeSoccer, 2023-24) :
  Bayern Munich    ≈ 37%   | Notre modèle : voir ci-dessus
  Real Madrid      ≈ 21%
  Manchester City  ≈ 19%
  PSG              ≈  0%   (confrontation interdite dans leurs données)

Note : les écarts sont attendus compte tenu du modèle de Bradley-Terry simplifié.
""")
