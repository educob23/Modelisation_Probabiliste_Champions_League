"""
exemple_huitiemes.py
--------------------
Reproduit l'exemple à 8 équipes du rapport de projet
(Manchester United, PSG, Liverpool, Tottenham vs Bayern, Juventus, Real Madrid, Porto)
et estime les probabilités de tirage par simulation de Monte-Carlo.

Lancer avec :
    python -m examples.exemple_huitiemes
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import copy
import ast

from src import (
    Equipe,
    tirage,
    tirage_monte_carlo,
    matrice_probabilites,
)
from src.equipe import calculer_compatibles, separer

# ---------------------------------------------------------------------------
# Définition des équipes (groupe, type, pays)
# ---------------------------------------------------------------------------
ManchesterUnited = Equipe("Manchester United", 1, "A", "Ang")
PSG              = Equipe("PSG",              1, "B", "Fra")
Liverpool        = Equipe("Liverpool",        1, "C", "Ang")
Tottenham        = Equipe("Tottenham",        1, "D", "Ang")

Bayern     = Equipe("Bayern Munich", 2, "A", "All")
Juventus   = Equipe("Juventus",      2, "B", "Ita")
RealMadrid = Equipe("Real Madrid",   2, "C", "Esp")
Porto      = Equipe("Porto",         2, "D", "Por")

liste_equipes = [ManchesterUnited, PSG, Liverpool, Tottenham,
                 Bayern, Juventus, RealMadrid, Porto]

# ---------------------------------------------------------------------------
# Exemple de tirage unique
# ---------------------------------------------------------------------------
print("=" * 60)
print("EXEMPLE DE TIRAGE UNIQUE")
print("=" * 60)

liste_copy = copy.deepcopy(liste_equipes)
calculer_compatibles(liste_copy)
T1, T2 = separer(liste_copy)
resultat = tirage(T1, T2)

if resultat:
    for t1, t2 in resultat.items():
        print(f"  {t1:<25} vs  {t2}")
else:
    print("  Impasse — aucun tirage valide trouvé (relancer).")

# ---------------------------------------------------------------------------
# Monte-Carlo : probabilités des configurations
# ---------------------------------------------------------------------------
N = 50_000
print(f"\n{'=' * 60}")
print(f"PROBABILITÉS DES CONFIGURATIONS  (N = {N:,} simulations)")
print("=" * 60)

proba_configs = tirage_monte_carlo(liste_equipes, N)
configs_triees = sorted(proba_configs.items(), key=lambda x: x[1], reverse=True)

for i, (config_str, prob) in enumerate(configs_triees, 1):
    print(f"\n  Configuration {i}  (p ≈ {prob:.4f})")
    config_dict = dict(ast.literal_eval(config_str.replace("OrderedDict", "")))
    for t1, t2 in config_dict.items():
        print(f"    {t1:<25} vs  {t2}")

# ---------------------------------------------------------------------------
# Monte-Carlo : matrice des probabilités par paires
# ---------------------------------------------------------------------------
print(f"\n{'=' * 60}")
print(f"MATRICE DES PROBABILITÉS PAR PAIRES  (N = {N:,} simulations)")
print("=" * 60)

matrice = matrice_probabilites(liste_equipes, N)
T2_noms = [e.nom for e in liste_equipes if e.type_equipe == 2]

en_tete = f"{'':25}" + "".join(f"{n[:12]:>14}" for n in T2_noms)
print(en_tete)
print("-" * (25 + 14 * len(T2_noms)))

for t1_nom, ligne in matrice.items():
    contenu = f"{t1_nom:<25}"
    for t2_nom in T2_noms:
        p = ligne[t2_nom]
        contenu += f"{'0':>14}" if p == 0.0 else f"{p*100:>13.1f}%"
    print(contenu)

print("\nNote : 0 signifie que la confrontation est interdite par les règles du tirage.")
