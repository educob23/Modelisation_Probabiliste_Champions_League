"""
simulations.py
--------------
Estimation des probabilités de tirage par la méthode de Monte-Carlo.

La fonction principale est ``tirage_monte_carlo``, qui répète le tirage
contraint N fois et comptabilise la fréquence d'apparition de chaque
configuration.

Comme la procédure de l'UEFA ne produit pas une distribution uniforme sur
les configurations valides (cf. analyse théorique), la simulation est la
méthode la plus pratique pour estimer ces probabilités avec précision.
"""

import copy
from collections import OrderedDict
from typing import Optional

from .equipe import Equipe, calculer_compatibles, separer
from .tirage import tirage


# ---------------------------------------------------------------------------
# Fonction interne
# ---------------------------------------------------------------------------

def _cle_configuration(matchs: dict[str, str]) -> str:
    """
    Convertit un résultat de tirage en une chaîne canonique et hachable.

    Les matchs sont triés alphabétiquement par le nom du premier de groupe,
    de sorte que deux tirages représentant la même configuration produisent
    la même clé, indépendamment de l'ordre dans lequel les matchs ont été formés.
    """
    return str(OrderedDict(sorted(matchs.items())))


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------

def tirage_monte_carlo(
    liste_equipes: list[Equipe],
    N: int,
    verbose: bool = False
) -> dict[str, float]:
    """
    Estime les probabilités de configuration par simulation de Monte-Carlo.

    Effectue ``N`` tirages indépendants et enregistre la fréquence relative
    de chaque configuration distincte. Les tirages aboutissant à une impasse
    (extrêmement rares sur des données réalistes) sont ignorés et ne comptent
    pas dans N.

    Paramètres
    ----------
    liste_equipes : list[Equipe]
        Les 2n équipes participant au tirage.
    N : int
        Nombre de simulations. 10 000 à 100 000 offrent généralement une
        précision à deux décimales.
    verbose : bool
        Si True, affiche un rapport d'avancement tous les 10 % des itérations.

    Retourne
    -------
    dict[str, float]
        Clés : chaînes canoniques de configuration. Valeurs : probabilités
        estimées (somme ≈ 1).

    Notes
    -----
    Les objets Equipe originaux ne sont jamais modifiés : chaque itération
    travaille sur une copie profonde.
    """
    compteur: dict[str, int] = {}
    succes = 0
    echecs = 0
    checkpoint = max(1, N // 10)

    for i in range(N):
        liste_copy = copy.deepcopy(liste_equipes)
        calculer_compatibles(liste_copy)
        T1, T2 = separer(liste_copy)

        resultat = tirage(T1, T2)

        if resultat is None:
            echecs += 1
            continue

        succes += 1
        cle = _cle_configuration(resultat)
        compteur[cle] = compteur.get(cle, 0) + 1

        if verbose and (i + 1) % checkpoint == 0:
            print(f"  {i + 1}/{N} itérations – {succes} succès, "
                  f"{echecs} impasses")

    if succes == 0:
        print("Avertissement : tous les tirages ont abouti à des impasses. "
              "Vérifiez les contraintes d'entrée.")
        return {}

    if echecs > 0:
        print(f"Avertissement : {echecs}/{N} tirages ont abouti à des impasses "
              f"et ont été ignorés.")

    # Normalisation sur les tirages réussis
    return {cle: count / succes for cle, count in compteur.items()}


def probabilite_match(
    equipe1: str,
    equipe2: str,
    liste_equipes: list[Equipe],
    N: int = 50_000
) -> float:
    """
    Estime la probabilité qu'*equipe1* affronte *equipe2* lors du tirage.

    Paramètres
    ----------
    equipe1 : str   – nom d'une équipe de type 1 (premier de groupe).
    equipe2 : str   – nom d'une équipe de type 2 (deuxième de groupe).
    liste_equipes : list[Equipe]
    N : int         – nombre d'itérations de Monte-Carlo.

    Retourne
    -------
    float
        Probabilité estimée dans [0, 1].

    Lève
    ----
    ValueError
        Si l'un des noms n'est pas trouvé dans *liste_equipes*.
    """
    noms = {e.nom for e in liste_equipes}
    for nom in (equipe1, equipe2):
        if nom not in noms:
            raise ValueError(f"Équipe '{nom}' introuvable dans liste_equipes.")

    compte = 0
    succes = 0

    for _ in range(N):
        liste_copy = copy.deepcopy(liste_equipes)
        calculer_compatibles(liste_copy)
        T1, T2 = separer(liste_copy)
        resultat = tirage(T1, T2)

        if resultat is None:
            continue
        succes += 1
        if resultat.get(equipe1) == equipe2:
            compte += 1

    return compte / succes if succes > 0 else 0.0


def matrice_probabilites(
    liste_equipes: list[Equipe],
    N: int = 50_000
) -> dict[str, dict[str, float]]:
    """
    Calcule la matrice complète des probabilités par paires pour un tirage.

    Retourne
    -------
    dict[str, dict[str, float]]
        ``matrice[nom_type1][nom_type2]`` = probabilité estimée que l'équipe
        de type 1 affronte l'équipe de type 2.
    """
    T1_noms = [e.nom for e in liste_equipes if e.type_equipe == 1]
    T2_noms = [e.nom for e in liste_equipes if e.type_equipe == 2]

    matrice: dict[str, dict[str, float]] = {n: {m: 0.0 for m in T2_noms}
                                             for n in T1_noms}
    succes = 0

    for _ in range(N):
        liste_copy = copy.deepcopy(liste_equipes)
        calculer_compatibles(liste_copy)
        T1, T2 = separer(liste_copy)
        resultat = tirage(T1, T2)

        if resultat is None:
            continue
        succes += 1
        for t1, t2 in resultat.items():
            if t1 in matrice and t2 in matrice[t1]:
                matrice[t1][t2] += 1

    if succes > 0:
        for t1 in matrice:
            for t2 in matrice[t1]:
                matrice[t1][t2] /= succes

    return matrice
