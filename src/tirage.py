"""
tirage.py
---------
Implémente le tirage au sort contraint utilisé lors des huitièmes de
finale de la Ligue des Champions UEFA.

Algorithme
----------
Le tirage utilise une heuristique **fail-first** (aussi appelée heuristique
des valeurs restantes minimales dans la littérature sur la satisfaction de
contraintes) : à chaque étape, on choisit l'équipe qui possède le *moins*
d'adversaires légaux restants. En cas d'égalité, une équipe est choisie
uniformément au hasard parmi les candidates.

Cette approche reproduit la procédure officielle de l'UEFA (tirage des
deuxièmes de groupe un par un, en ignorant les paires impossibles) tout en
évitant les biais systématiques.

Remarque sur les impasses
--------------------------
L'heuristique gloutonne ne garantit pas qu'un tirage valide sera toujours
trouvé, même lorsqu'il en existe un. Dans le cas (très rare) d'une impasse
(une équipe n'a plus d'adversaire légal), la fonction retourne ``None``
plutôt que de lever une exception. Les appelants qui ont besoin d'un résultat
garanti peuvent relancer la fonction, ou recourir à un algorithme de
backtracking complet (non implémenté ici car inutile pour toutes les
configurations réalistes de la Ligue des Champions).
"""

import random
import copy
from typing import Optional

from .equipe import Equipe, calculer_compatibles, separer


# ---------------------------------------------------------------------------
# Fonctions internes
# ---------------------------------------------------------------------------

def _minimum_compatibles(T: list[Equipe]) -> int:
    """Retourne le plus petit ``len(equipes_compatibles)`` parmi les équipes de *T*."""
    return min(len(e.equipes_compatibles) for e in T)


def _choisir_equipe_prioritaire(T: list[Equipe]) -> Equipe:
    """
    Retourne l'équipe de *T* ayant le moins d'adversaires légaux (fail-first).
    Les égalités sont résolues uniformément au hasard pour éviter tout biais
    déterministe.
    """
    m = _minimum_compatibles(T)
    candidats = [e for e in T if len(e.equipes_compatibles) == m]
    return random.choice(candidats)


def _eliminer_equipe(equipe: Equipe, T: list[Equipe]) -> None:
    """
    Supprime *equipe* du pool *T* et de la liste ``equipes_compatibles``
    de toutes les autres équipes dans *T*. Modifie *T* en place.
    """
    for e in T:
        e.equipes_compatibles = [
            c for c in e.equipes_compatibles if c.nom != equipe.nom
        ]
    T[:] = [e for e in T if e.nom != equipe.nom]


def _eliminer_de_liste_compatible(equipe1: Equipe, equipe2: Equipe) -> None:
    """Supprime *equipe2* de la liste des compatibles de *equipe1*."""
    equipe1.equipes_compatibles = [
        e for e in equipe1.equipes_compatibles if e.nom != equipe2.nom
    ]


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------

def tirage(T1: list[Equipe],
           T2: list[Equipe]) -> Optional[dict[str, str]]:
    """
    Effectue un tirage au sort contraint entre les premiers de groupe (T1)
    et les deuxièmes (T2).

    À chaque étape :
      1. L'équipe de type 1 avec le moins d'adversaires légaux est sélectionnée.
      2. L'un de ses adversaires légaux est choisi uniformément au hasard.
      3. Les deux équipes sont retirées du pool restant, et l'adversaire choisi
         est retiré des listes de compatibles de toutes les autres équipes.

    Paramètres
    ----------
    T1 : list[Equipe]   – premiers de groupe (type 1), *modifiée en place*.
    T2 : list[Equipe]   – deuxièmes de groupe (type 2), *modifiée en place*.

    Retourne
    -------
    dict[str, str]
        Dictionnaire ``{nom_premier: nom_deuxième}`` pour chaque match.
    None
        Si l'algorithme atteint une impasse (aucun tirage valide possible depuis
        l'état courant). Relancer la fonction avec une copie fraîche de T1/T2.
    """
    matchs: dict[str, str] = {}

    while T1 and T2:
        equipe = _choisir_equipe_prioritaire(T1)

        if not equipe.equipes_compatibles:
            # Impasse — le tirage partiel ne peut pas être complété.
            return None

        adversaire = random.choice(equipe.equipes_compatibles)
        matchs[equipe.nom] = adversaire.nom

        _eliminer_equipe(equipe, T1)
        _eliminer_equipe(adversaire, T2)

        # L'adversaire choisi est pris ; on le retire des listes de compatibles
        # de toutes les équipes de type 1 restantes.
        for e in T1:
            _eliminer_de_liste_compatible(e, adversaire)

    return matchs


def tirage_sur(liste_equipes: list[Equipe]) -> Optional[dict[str, str]]:
    """
    Fonction de haut niveau : calcule les compatibles, sépare les équipes
    et effectue le tirage.

    Travaille sur une copie profonde pour ne jamais modifier la liste originale.

    Paramètres
    ----------
    liste_equipes : list[Equipe]

    Retourne
    -------
    dict[str, str] ou None
    """
    liste_copy = copy.deepcopy(liste_equipes)
    calculer_compatibles(liste_copy)
    T1, T2 = separer(liste_copy)
    return tirage(T1, T2)


def tirage_demies(liste_equipes: list[Equipe]) -> dict[str, str]:
    """
    Tirage entièrement aléatoire sans contraintes (ex. demi-finales) :
    toute équipe peut affronter toute autre.

    Paramètres
    ----------
    liste_equipes : list[Equipe]
        Liste de longueur paire. Modifiée en place (les équipes sont retirées).

    Retourne
    -------
    dict[str, str]
    """
    pool = list(liste_equipes)
    matchs: dict[str, str] = {}
    while len(pool) >= 2:
        idx1 = random.randrange(len(pool))
        e1 = pool.pop(idx1)
        idx2 = random.randrange(len(pool))
        e2 = pool.pop(idx2)
        matchs[e1.nom] = e2.nom
    return matchs
