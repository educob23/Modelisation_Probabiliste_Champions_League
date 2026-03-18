"""
probabilites.py
---------------
Modèles de probabilité de victoire pour les tours à élimination directe
de la Ligue des Champions UEFA.

Modèle
------
Nous utilisons le **modèle de Bradley-Terry** : si l'équipe A possède
l'indice UEFA ``a`` et l'équipe B l'indice ``b``, la probabilité que A
batte B lors d'un match est :

    P(A bat B) = a / (a + b)

Il s'agit d'une hypothèse simplificatrice. Les résultats réels dépendent
de nombreux autres facteurs (forme du moment, blessures, avantage du
terrain, etc.). Le coefficient UEFA est utilisé comme proxy de la force
globale d'une équipe.

L'attribut ``indice`` de chaque objet ``Equipe`` doit être renseigné
avant d'appeler ces fonctions.

Références
----------
- Bradley, R. A., & Terry, M. E. (1952). Rank analysis of incomplete block
  designs: I. The method of paired comparisons. Biometrika, 39(3/4), 324-345.
"""

from .equipe import Equipe


# ---------------------------------------------------------------------------
# Fonction interne
# ---------------------------------------------------------------------------

def _p(a: float, b: float) -> float:
    """Probabilité Bradley-Terry : P(équipe d'indice a bat équipe d'indice b)."""
    if a + b == 0:
        raise ValueError("La somme des indices est nulle — impossible de calculer la probabilité.")
    return a / (a + b)


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------

def proba_victoire_demies(
    configuration: dict[Equipe, Equipe],
    equipe: Equipe
) -> float:
    """
    Probabilité qu'*equipe* remporte le tournoi en partant des demi-finales
    dans la configuration *configuration*.

    Formule (Bradley-Terry, 2 matchs à gagner) :

        P(a gagne) = P(a bat b) × [P(c bat d)×P(a bat c)
                                   + P(d bat c)×P(a bat d)]

    où ``a`` est notre équipe, ``b`` son adversaire en demi-finale, et
    {c, d} forment l'autre demi-finale.

    Paramètres
    ----------
    configuration : dict[Equipe, Equipe]
        Tirage des demi-finales : {équipe_A: équipe_B, équipe_C: équipe_D}.
        Doit contenir exactement 2 matchs (4 équipes).
    equipe : Equipe
        L'équipe dont on calcule la probabilité de victoire.

    Retourne
    -------
    float  dans [0, 1]

    Lève
    ----
    ValueError
        Si *equipe* n'est pas trouvée dans *configuration* ou si un indice est None.
    """
    config = dict(configuration)

    if equipe in config:
        adversaire_direct = config.pop(equipe)
    else:
        inverted = {v: k for k, v in config.items()}
        if equipe not in inverted:
            raise ValueError(f"'{equipe.nom}' introuvable dans la configuration.")
        adversaire_direct = inverted[equipe]
        config.pop(adversaire_direct)

    a = equipe.indice
    b = adversaire_direct.indice

    if a is None or b is None:
        raise ValueError("Toutes les équipes doivent avoir un attribut 'indice' non nul.")

    (e_c, e_d) = list(config.items())[0]
    c, d = e_c.indice, e_d.indice

    if c is None or d is None:
        raise ValueError("Toutes les équipes doivent avoir un attribut 'indice' non nul.")

    return _p(a, b) * (_p(c, d) * _p(a, c) + _p(d, c) * _p(a, d))


def proba_victoire_quarts(
    configuration: dict[Equipe, Equipe],
    equipe: Equipe
) -> float:
    """
    Probabilité qu'*equipe* remporte le tournoi en partant des quarts de finale
    dans la configuration *configuration*.

    La formule marginalise sur toutes les demi-finales possibles issues des
    quatre matchs de quarts, en appliquant le modèle Bradley-Terry à chaque
    match individuel.

    Paramètres
    ----------
    configuration : dict[Equipe, Equipe]
        Tirage des quarts de finale : 4 matchs, 8 équipes.
    equipe : Equipe
        L'équipe dont on calcule la probabilité de victoire.

    Retourne
    -------
    float  dans [0, 1]
    """
    config = dict(configuration)

    if equipe in config:
        adversaire_direct = config.pop(equipe)
    else:
        inverted = {v: k for k, v in config.items()}
        if equipe not in inverted:
            raise ValueError(f"'{equipe.nom}' introuvable dans la configuration.")
        adversaire_direct = inverted[equipe]
        config.pop(adversaire_direct)

    a = equipe.indice
    b = adversaire_direct.indice

    if None in (a, b):
        raise ValueError("Toutes les équipes doivent avoir un attribut 'indice' non nul.")

    indices = []
    for k, v in config.items():
        if k.indice is None or v.indice is None:
            raise ValueError("Toutes les équipes doivent avoir un attribut 'indice' non nul.")
        indices.extend([k.indice, v.indice])

    c, d, e, f, g, h = indices  # noqa: E741

    # Formule dérivée dans le rapport (développement de l'arbre du tournoi) :
    numerator = (
        a**3 * c * (a + d) + a**3 * d * (a + c)
    )
    denominator = (a + b) * (c + d) * (a + d) * (a + b) * (e + f) * (g + h)

    bracket = (
        (e**2 * g * (h + e) + e**2 * h * (g + e)) / ((a + e) * (g + e) * (h + e))
        + (f**2 * g * (g + h) + f**2 * h * (g + f)) / ((a + f) * (g + f) * (f + h))
        + (g**2 * e * (g + f) + g**2 * f * (g + e)) / ((a + g) * (g + e) * (g + h))
        + (h**2 * e * (h + f) + h**2 * f * (h + e)) / ((a + h) * (h + e) * (h + f))
    )

    if denominator == 0:
        return 0.0

    return (numerator / denominator) * bracket


def afficher_probabilites(
    configuration: dict[Equipe, Equipe],
    stade: str = "quarts"
) -> None:
    """
    Affiche les probabilités de victoire de toutes les équipes d'une configuration.

    Paramètres
    ----------
    configuration : dict[Equipe, Equipe]
    stade : str   – 'quarts' ou 'demies'
    """
    fn = proba_victoire_quarts if stade == "quarts" else proba_victoire_demies
    print(f"\n{'=' * 55}")
    print(f"Probabilités de victoire — depuis les {stade}")
    print("=" * 55)
    toutes_equipes = list(configuration.keys()) + list(configuration.values())
    resultats = []
    for team in toutes_equipes:
        try:
            p = fn(configuration, team)
            resultats.append((team.nom, p))
        except Exception as exc:
            resultats.append((team.nom, f"Erreur : {exc}"))
    resultats.sort(key=lambda x: x[1] if isinstance(x[1], float) else -1,
                   reverse=True)
    for nom, p in resultats:
        barre = "█" * int(p * 40) if isinstance(p, float) else ""
        if isinstance(p, float):
            print(f"  {nom:<25} {p:.4f}  {barre}")
        else:
            print(f"  {nom:<25} {p}")
