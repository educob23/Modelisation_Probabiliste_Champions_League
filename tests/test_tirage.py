"""
tests/test_tirage.py
--------------------
Tests unitaires et d'intégration pour l'algorithme de tirage.

Lancer avec :
    python -m pytest tests/ -v
ou :
    python tests/test_tirage.py
"""

import copy
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.equipe import Equipe, calculer_compatibles, separer
from src.tirage import tirage, tirage_sur
from src.simulations import tirage_monte_carlo


# ---------------------------------------------------------------------------
# Jeux de données
# ---------------------------------------------------------------------------

def creer_6_equipes():
    """Exemple à 6 équipes du rapport (3 matchs, 2 configurations valides)."""
    MU  = Equipe("Manchester United", 1, "A", "Ang")
    PSG = Equipe("PSG",              1, "B", "Fra")
    LIV = Equipe("Liverpool",        1, "C", "Ang")
    BAY = Equipe("Bayern Munich",    2, "A", "All")
    JUV = Equipe("Juventus",         2, "B", "Ita")
    REA = Equipe("Real Madrid",      2, "C", "Esp")
    return [MU, PSG, LIV, BAY, JUV, REA]


def creer_8_equipes():
    """Exemple à 8 équipes du rapport (9 configurations valides)."""
    MU  = Equipe("Manchester United", 1, "A", "Ang")
    PSG = Equipe("PSG",              1, "B", "Fra")
    LIV = Equipe("Liverpool",        1, "C", "Ang")
    TOT = Equipe("Tottenham",        1, "D", "Ang")
    BAY = Equipe("Bayern Munich",    2, "A", "All")
    JUV = Equipe("Juventus",         2, "B", "Ita")
    REA = Equipe("Real Madrid",      2, "C", "Esp")
    POR = Equipe("Porto",            2, "D", "Por")
    return [MU, PSG, LIV, TOT, BAY, JUV, REA, POR]


def creer_impossible():
    """
    Configuration sans tirage valide (condition de Hall non respectée) :
    4 équipes anglaises de type 1, mais le type 2 contient 3 équipes anglaises
    + 1 équipe française. Hall échoue : E={MC,MU,TOT,LIV} mais seul le PSG
    (Fra) est un adversaire légal → card(N(E))=1 < 4=card(E).
    """
    MC  = Equipe("Manchester City",  1, "A", "Ang")
    MU  = Equipe("Manchester United",1, "B", "Ang")
    TOT = Equipe("Tottenham",        1, "C", "Ang")
    LIV = Equipe("Liverpool",        1, "D", "Ang")
    SC  = Equipe("Schalke 04",       2, "E", "Ang")
    DOR = Equipe("Dortmund",         2, "F", "Ang")
    BAY = Equipe("Bayern",           2, "G", "Ang")
    PSG = Equipe("PSG",              2, "H", "Fra")
    return [MC, MU, TOT, LIV, SC, DOR, BAY, PSG]


# ---------------------------------------------------------------------------
# Tests : equipe.py
# ---------------------------------------------------------------------------

def test_separer_longueurs():
    liste = creer_6_equipes()
    T1, T2 = separer(liste)
    assert len(T1) == 3
    assert len(T2) == 3


def test_separer_types():
    liste = creer_6_equipes()
    T1, T2 = separer(liste)
    assert all(e.type_equipe == 1 for e in T1)
    assert all(e.type_equipe == 2 for e in T2)


def test_calculer_compatibles_meme_groupe():
    """Manchester United (type 1, groupe A) ne peut pas affronter Bayern (type 2, groupe A)."""
    liste = creer_6_equipes()
    calculer_compatibles(liste)
    mu  = next(e for e in liste if e.nom == "Manchester United")
    bay = next(e for e in liste if e.nom == "Bayern Munich")
    assert bay not in mu.equipes_compatibles


def test_calculer_compatibles_meme_pays():
    """Deux équipes du même pays ne doivent pas être compatibles."""
    A = Equipe("A", 1, "X", "Esp")
    B = Equipe("B", 2, "Y", "Esp")
    C = Equipe("C", 2, "Z", "Fra")
    sous_liste = [A, B, C]
    calculer_compatibles(sous_liste)
    assert B not in A.equipes_compatibles
    assert C in A.equipes_compatibles


# ---------------------------------------------------------------------------
# Tests : tirage.py
# ---------------------------------------------------------------------------

def test_tirage_nombre_matchs():
    liste = creer_6_equipes()
    resultat = tirage_sur(liste)
    assert resultat is not None
    assert len(resultat) == 3


def test_tirage_pas_meme_groupe():
    liste = creer_6_equipes()
    groupes = {e.nom: e.groupe for e in liste}
    for _ in range(200):
        resultat = tirage_sur(liste)
        if resultat is None:
            continue
        for t1_nom, t2_nom in resultat.items():
            assert groupes[t1_nom] != groupes[t2_nom], \
                f"Match de même groupe : {t1_nom} vs {t2_nom}"


def test_tirage_pas_meme_pays():
    liste = creer_6_equipes()
    pays = {e.nom: e.pays for e in liste}
    for _ in range(200):
        resultat = tirage_sur(liste)
        if resultat is None:
            continue
        for t1_nom, t2_nom in resultat.items():
            assert pays[t1_nom] != pays[t2_nom], \
                f"Match de même pays : {t1_nom} vs {t2_nom}"


def test_tirage_types_corrects():
    liste = creer_6_equipes()
    types = {e.nom: e.type_equipe for e in liste}
    for _ in range(200):
        resultat = tirage_sur(liste)
        if resultat is None:
            continue
        for t1_nom, t2_nom in resultat.items():
            assert types[t1_nom] == 1
            assert types[t2_nom] == 2


def test_tirage_impossible_retourne_none():
    """Pour une configuration impossible, l'algorithme doit retourner None."""
    liste = creer_impossible()
    resultats = [tirage_sur(liste) for _ in range(50)]
    assert any(r is None for r in resultats), \
        "Au moins un None attendu pour la configuration impossible"


# ---------------------------------------------------------------------------
# Tests : simulations.py
# ---------------------------------------------------------------------------

def test_monte_carlo_somme_a_un():
    liste = creer_6_equipes()
    probs = tirage_monte_carlo(liste, N=5_000)
    total = sum(probs.values())
    assert abs(total - 1.0) < 0.02, f"Les probabilités somment à {total}, attendu ≈ 1"


def test_monte_carlo_6equipes_deux_configs():
    """L'exemple à 6 équipes possède exactement 2 configurations valides."""
    liste = creer_6_equipes()
    probs = tirage_monte_carlo(liste, N=20_000)
    assert len(probs) == 2, f"2 configurations attendues, obtenu {len(probs)}"


def test_monte_carlo_8equipes_neuf_configs():
    """L'exemple à 8 équipes possède exactement 9 configurations valides."""
    liste = creer_8_equipes()
    probs = tirage_monte_carlo(liste, N=30_000)
    assert len(probs) == 9, f"9 configurations attendues, obtenu {len(probs)}"


def test_6equipes_configs_equiprobables():
    """
    Pour l'exemple à 6 équipes, le rapport démontre que les deux configurations
    ont la même probabilité (1/2). Vérifié à ±5 points de pourcentage.
    """
    liste = creer_6_equipes()
    probs = tirage_monte_carlo(liste, N=30_000)
    for config, p in probs.items():
        assert abs(p - 0.5) < 0.05, \
            f"Probabilité {p:.4f} s'écarte de 0,5 de plus de 5 pp"


# ---------------------------------------------------------------------------
# Exécution directe
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    tests = [
        test_separer_longueurs,
        test_separer_types,
        test_calculer_compatibles_meme_groupe,
        test_calculer_compatibles_meme_pays,
        test_tirage_nombre_matchs,
        test_tirage_pas_meme_groupe,
        test_tirage_pas_meme_pays,
        test_tirage_types_corrects,
        test_tirage_impossible_retourne_none,
        test_monte_carlo_somme_a_un,
        test_monte_carlo_6equipes_deux_configs,
        test_monte_carlo_8equipes_neuf_configs,
        test_6equipes_configs_equiprobables,
    ]
    reussis, echoues = 0, 0
    for t in tests:
        try:
            t()
            print(f"  OK    {t.__name__}")
            reussis += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
            echoues += 1
        except Exception as e:
            print(f"  ERR   {t.__name__}: {e}")
            echoues += 1
    print(f"\n{reussis}/{reussis + echoues} tests réussis.")
