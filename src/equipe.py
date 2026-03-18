"""
equipe.py
---------
Définit la classe Equipe et les fonctions utilitaires pour gérer
la compatibilité entre équipes lors du tirage au sort des huitièmes
de finale de la Ligue des Champions UEFA.

Contraintes appliquées :
  1. Une équipe classée première (type 1) doit affronter une équipe
     classée deuxième (type 2).
  2. Deux équipes du même groupe ne peuvent pas s'affronter.
  3. Deux équipes du même pays ne peuvent pas s'affronter.
"""


class Equipe:
    """
    Représente un club participant au tirage au sort des huitièmes
    de finale de la Ligue des Champions UEFA.

    Attributs
    ----------
    nom : str
        Nom du club.
    type_equipe : int
        1 si le club a terminé premier de son groupe, 2 s'il a terminé deuxième.
    groupe : str
        Lettre du groupe (ex. 'A', 'B', ..., 'H').
    pays : str
        Code pays (ex. 'Esp', 'Fra', 'Ang').
    indice : float ou None
        Coefficient UEFA du club, utilisé pour les modèles de probabilité
        de victoire. Optionnel — requis uniquement pour les fonctions de
        probabilites.py.
    equipes_compatibles : list[Equipe]
        Liste des équipes que ce club peut légalement affronter lors du tirage.
        Peuplée/réinitialisée par calculer_compatibles().
    """

    def __init__(self, nom: str, type_equipe: int, groupe: str, pays: str,
                 indice: float = None):
        self.nom = nom
        self.type_equipe = type_equipe
        self.groupe = groupe
        self.pays = pays
        self.indice = indice
        self.equipes_compatibles: list["Equipe"] = []

    def __repr__(self) -> str:
        return f"Equipe({self.nom!r}, type={self.type_equipe}, groupe={self.groupe!r})"

    def __str__(self) -> str:
        return self.nom


# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------

def calculer_equipes_compatibles(equipe: "Equipe",
                                  liste_equipes: list["Equipe"]) -> list["Equipe"]:
    """
    Retourne la liste des équipes pouvant légalement affronter *equipe*
    lors du tirage.

    Une équipe est compatible si elle :
      - appartient au type opposé (1 vs 2),
      - provient d'un groupe différent,
      - provient d'un pays différent.

    Paramètres
    ----------
    equipe : Equipe
    liste_equipes : list[Equipe]

    Retourne
    -------
    list[Equipe]
    """
    return [
        e for e in liste_equipes
        if e.type_equipe != equipe.type_equipe
        and e.groupe != equipe.groupe
        and e.pays != equipe.pays
    ]


def calculer_compatibles(liste_equipes: list["Equipe"]) -> None:
    """
    Remplit l'attribut ``equipes_compatibles`` de chaque équipe dans
    *liste_equipes* en respectant les trois contraintes du tirage.

    Modifie la liste en place ; ne retourne rien.
    """
    for equipe in liste_equipes:
        equipe.equipes_compatibles = calculer_equipes_compatibles(
            equipe, liste_equipes
        )


def separer(liste_equipes: list["Equipe"]) -> tuple[list, list]:
    """
    Sépare *liste_equipes* en premiers de groupe (type 1) et deuxièmes (type 2).

    Retourne
    -------
    tuple[list[Equipe], list[Equipe]]
        (T1, T2) où T1 contient les équipes de type 1 et T2 celles de type 2.

    Lève
    ----
    ValueError
        Si les deux listes n'ont pas la même longueur (tirage impossible).
    """
    T1 = [e for e in liste_equipes if e.type_equipe == 1]
    T2 = [e for e in liste_equipes if e.type_equipe == 2]
    if len(T1) != len(T2):
        raise ValueError(
            f"Nombre inégal d'équipes de type 1 ({len(T1)}) et de type 2 ({len(T2)})."
        )
    return T1, T2


def afficher_equipe(equipe: "Equipe") -> None:
    """Affiche les informations d'une équipe et sa liste d'adversaires compatibles."""
    compatibles_str = ", ".join(e.nom for e in equipe.equipes_compatibles)
    print(
        f"{equipe.nom} | type={equipe.type_equipe} | groupe={equipe.groupe} "
        f"| pays={equipe.pays} | compatibles=[{compatibles_str}]"
    )
