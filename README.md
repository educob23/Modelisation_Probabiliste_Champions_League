# Tirage au sort de la Ligue des Champions — Modélisation Probabiliste

*Analyse combinatoire et probabiliste du tirage au sort des huitièmes de finale
de la Ligue des Champions UEFA, combinant mathématiques théoriques et simulation
de Monte-Carlo.*

**Auteurs :** Matias Lievain-Paredes, Jeremy Rakotonirina, Eduardo Cobos Fernandez, Amine Berrahma  
**Cours :** LDDIM 1, Semestre 2 — Projet Maths-Informatique

---

## Présentation

Le tirage au sort des huitièmes de finale de la Ligue des Champions est loin d'être
uniformément aléatoire. Trois contraintes strictes régissent les rencontres possibles :

1. **Contrainte de type** — un premier de groupe (type 1) doit affronter un deuxième de groupe (type 2).
2. **Contrainte de groupe** — deux équipes du même groupe ne peuvent pas se rencontrer.
3. **Contrainte de nationalité** — deux clubs du même pays ne peuvent pas se rencontrer.

Ce projet analyse l'influence de ces contraintes sur les probabilités de tirage.
Nous montrons théoriquement que la procédure de tirage de l'UEFA **ne produit pas
une distribution uniforme** sur les configurations valides, et nous estimons les
vraies probabilités par simulation de Monte-Carlo.

Nous modélisons également les **probabilités de victoire** dans les tours à
élimination directe à l'aide du modèle de Bradley-Terry, calibré avec les
coefficients UEFA.

Les données utilisées (coefficients UEFA, configurations de groupes) correspondent à la saison 2023-24 de la Ligue des Champions.

---

## Structure du projet

```
champions-league-draw/
│
├── src/                                    # Bibliothèque principale
│   ├── __init__.py
│   ├── equipe.py                           # Classe Equipe + fonctions de 
│   ├── tirage.py                           # Algorithme de tirage contraint
│   ├── simulations.py                      # Estimation Monte-Carlo
│   └── probabilites.py                     # Modèles de probabilité de victoire
│
├── examples/                               # Scripts exécutables
│   ├── exemple_huitiemes.py                # Tirage huitièmes + matrice de 
│   └── exemple_probabilites_victoire.py    # Probabilités de victoire QF/demies
│
├── tests/
│   └── test_tirage.py                      # 13 tests unitaires et d'intégration
│
├── requirements.txt
└── README.md
```

---

## Rappel mathématique

### 1. Dénombrement des configurations valides

Avec la seule contrainte de type (n premiers vs n deuxièmes de groupe), le nombre
de configurations valides est **n!** — argument de bijection simple. Pour le tour
complet (n = 8) cela donne 8! = 40 320 configurations avant d'appliquer les deux
autres contraintes.

### 2. Non-uniformité des probabilités

La procédure de l'UEFA fonctionne ainsi : on tire un deuxième de groupe, puis on
tire uniformément au hasard un premier de groupe compatible parmi ceux encore
disponibles, et on recommence. Cette procédure séquentielle attribue une probabilité
différente à chaque configuration selon le nombre de séquences de tirage qui y mènent.

**Exemple (8 équipes, contraintes 1+2 uniquement) :** Il existe 9 configurations valides.
L'une d'entre elles (Manchester United–Juventus, PSG–Bayern, Liverpool–Porto,
Tottenham–Real Madrid) peut être obtenue par 20 séquences de tirage distinctes.
Sa probabilité est :

```
P = 4 × (1/108) + 16 × (1/288) = 5/54 ≈ 9,26%
```

Si la distribution était uniforme, chaque configuration aurait une probabilité
1/9 ≈ 11,1%. Comme 9 × 5/54 = 45/54 ≠ 1, la distribution est **non uniforme**.

### 3. Théorème de Hall et tirages impossibles

L'ajout de la contrainte de nationalité peut rendre certains tirages impossibles.
Le théorème du mariage de Hall fournit un critère simple : un tirage valide existe
**si et seulement si** pour tout sous-ensemble S d'équipes de type 1, l'ensemble des
adversaires compatibles N(S) vérifie |N(S)| ≥ |S|.

### 4. Modèle de Bradley-Terry

Pour les probabilités de victoire en match, nous utilisons le modèle de Bradley-Terry :
étant donné les coefficients UEFA *a* (équipe A) et *b* (équipe B),

```
P(A bat B) = a / (a + b)
```

Ce modèle est appliqué récursivement sur l'arbre du tournoi pour calculer la
probabilité de victoire finale de chaque équipe depuis les quarts de finale ou
les demi-finales.

---

## Algorithme : heuristique fail-first

L'algorithme de tirage implémente une **heuristique des valeurs restantes minimales
(fail-first)** :

1. Parmi toutes les équipes de type 1 restantes, sélectionner celle qui possède le
   *moins* d'adversaires légaux.
2. Choisir l'un de ses adversaires légaux uniformément au hasard.
3. Retirer les deux équipes et mettre à jour toutes les listes de compatibilité.
4. Répéter jusqu'à ce que toutes les équipes soient appariées, ou retourner `None`
   en cas d'impasse.

Cette approche reproduit la procédure UEFA tout en minimisant le risque d'impasse.
En pratique, les impasses sont extrêmement rares pour les configurations réalistes
de la Ligue des Champions.

> **Note sur les impasses :** L'heuristique gloutonne ne garantit pas de trouver un
> tirage valide même lorsqu'il en existe un. Pour toute configuration réaliste de la
> Ligue des Champions (16 équipes, contraintes standard), ce cas ne se produit jamais.
> En cas d'impasse, il suffit de relancer — la probabilité d'impasses répétées est
> négligeable.

---

## Résultats principaux

| Scénario | Configurations | Distribution |
|---|---|---|
| 3 matchs, contraintes 1+2 | 2 | Uniforme (p = 1/2 chacune) |
| 4 matchs, contraintes 1+2 | 9 | **Non uniforme** |
| 4 matchs, toutes contraintes | ≤ 9 | Non uniforme ; certains tirages impossibles |

**Modèle de probabilité de victoire (QF, étude de cas 2023-24) :**

| Équipe | Indice UEFA | P(victoire) — Bradley-Terry |
|---|---|---|
| Manchester City | 148 | 1er |
| Bayern Munich | 143 | 2e |
| Real Madrid | 130 | 3e |
| PSG | 116 | 4e |
| Borussia Dortmund | 92 | 5e |
| Barcelone | 91 | 6e |
| Atletico de Madrid | 89 | 7e |
| Arsenal | 72 | 8e |

---

## Utilisation

Ici on utilise les équipes : PSG, Real Madrid, BVB, Bayern de Munich, Manchester City, Atletico de Madrid, Barcelone FC et Arsenal. Et on leurs attribue l'indice que UEFA leurs a donné au moment de notre étude. Les équipes et leurs indices peuvent bien sûr être modifiés pour faire des calculs de probabilités en accord avec le présent si le projet est lancée dans le futur.

### Démarrage rapide

```python
from src import Equipe, tirage_sur, tirage_monte_carlo, matrice_probabilites

# Définir les équipes : Equipe(nom, type, groupe, pays, [indice_uefa])
equipes = [
    Equipe("Manchester United", 1, "A", "Ang"),
    Equipe("PSG",               1, "B", "Fra"),
    Equipe("Liverpool",         1, "C", "Ang"),
    Equipe("Tottenham",         1, "D", "Ang"),
    Equipe("Bayern Munich",     2, "A", "All"),
    Equipe("Juventus",          2, "B", "Ita"),
    Equipe("Real Madrid",       2, "C", "Esp"),
    Equipe("Porto",             2, "D", "Por"),
]

# Tirage unique
resultat = tirage_sur(equipes)
for t1, t2 in resultat.items():
    print(f"{t1} vs {t2}")

# Estimer les probabilités des configurations
probs = tirage_monte_carlo(equipes, N=50_000)
for config, p in sorted(probs.items(), key=lambda x: -x[1]):
    print(f"p ≈ {p:.4f}")

# Matrice complète des probabilités par paires
matrice = matrice_probabilites(equipes, N=50_000)
```

### Probabilité de victoire depuis les quarts de finale

```python
from src import Equipe, proba_victoire_quarts

PSG    = Equipe("PSG",    1, "B", "Fra", indice=116)
Real   = Equipe("Real",   2, "C", "Esp", indice=130)
BVB    = Equipe("BVB",    2, "A", "All", indice=92)
Bayern = Equipe("Bayern", 1, "D", "All", indice=143)
City   = Equipe("City",   1, "C", "Ang", indice=148)
Atl    = Equipe("Atletico", 2, "C", "Esp", indice=89)
Barca  = Equipe("Barca",  2, "E", "Esp", indice=91)
Arsenal= Equipe("Arsenal",1, "E", "Ang", indice=72)

config = {PSG: Barca, Real: City, Atl: BVB, Bayern: Arsenal}
print(proba_victoire_quarts(config, PSG))
```

### Lancer les exemples

```bash
python -m examples.exemple_huitiemes
python -m examples.exemple_probabilites_victoire
```

### Lancer les tests

```bash
python tests/test_tirage.py
# ou avec pytest :
pip install pytest
pytest tests/ -v
```

---

## Prérequis

```
python >= 3.10   # pour les annotations de type génériques natives (list[X], dict[X,Y])
```

Aucune bibliothèque tierce n'est requise. `pytest` est optionnel pour le lanceur de tests.

```bash
pip install pytest   # optionnel
```

---

## Possibles approfondissements

- **Énumération exacte** de toutes les configurations valides (faisable pour n ≤ 8, par backtracking).
- **Échantillonnage uniforme** par rejet ou par MCMC (chaîne de Markov Monte-Carlo).
- **Modèle étendu** incorporant la forme récente de l'équipe, les blessures et l'avantage du terrain pour avoir des probabilités de victoire plus véridiques.
