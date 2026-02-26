# ReinforcementLearning_IA_Game

## Auteurs

- HAMMOU Camillia
- DUDAS Denisa

Projet académique - 5AL1, 2024-2025

# Q-Learning Puissance 4

Agent intelligent qui apprend à jouer à Puissance 4 via Q-Learning avec approximation d'états.

## Résumé du Projet

C'est un projet académique de 2024-2025 où on a développé un agent capable d'apprendre à jouer à Puissance 4. Le défi principal : l'espace d'états du jeu est énorme (3^42 ≈ 1.48 × 10^20 états théoriques). 

Après plusieurs itérations (4 versions), on a trouvé une solution : **approximation d'états par feature extraction**. Résultat final : **89.1% de victoires** contre un adversaire apprenant la même stratégie.


https://github.com/user-attachments/assets/8da0daa1-a4e9-4963-9b46-7ca57cc8eec9


## Installation

```bash
pip install arcade numpy
python3 main.py
```

## Comment ça marche

### Algorithme Q-Learning

L'agent apprend en utilisant la formule classique :

```
Q(s,a) ← Q(s,a) + α × [r + γ × max Q(s',a') - Q(s,a)]
```

Paramètres :
- **α** (alpha) = 0.5 : taux d'apprentissage
- **γ** (gamma) = 0.95 : facteur d'actualisation
- **ε** (epsilon) = 0.25 : taux d'exploration initial (décroissance 0.9999/partie)

### Le Problème : Espace d'États Énorme

La grille 6×7 donne 3^42 états théoriques. Impossible à tous les mémoriser. On a testé 4 approches :

1. **V1** : Adversaire aléatoire → 46% victoires (variance énorme)
2. **V2** : Deux agents apprennent → 52.6% (instabilité, cycle infini)
3. **V3** : Grille réduite 5×6 → 95% (mais change le jeu entièrement)
4. **V4** : Approximation d'états  → 89.1% (SOLUTION)

### La Solution : Feature Extraction

Au lieu de mémoriser chaque état exact, on extrait 8 features :

1. Nombre de pions joueur 1 (0-6)
2. Nombre de pions joueur 2 (0-6)
3. Menaces joueur 1 (2+ alignés)
4. Menaces joueur 2
5. Opportunités joueur 1 (gagner en 1 coup)
6. Opportunités joueur 2
7. Contrôle du centre (colonnes 2,3,4)
8. Distribution verticale (haut vs bas)

Cela réduit l'espace d'états de 1500+ à ~160 tout en gardant la grille 6×7 originale.

## Utilisation

### Mode Entraînement

```bash
python3 main.py
```

Appuyez sur **T** pour activer/désactiver le mode entraînement. En mode entraînement, l'agent apprend à chaque partie.
|

### Entraîner l'agent

```python
# Dans main.py, le code lance déjà l'entraînement
# L'agent apprend contre lui-même (co-apprentissage)
# Les données sont sauvegardées automatiquement
```

## Résultats et Validation

### Courbe d'Apprentissage

L'agent converge en 3 phases :
- **0-300 parties** : Découverte rapide (30% → 80%)
- **300-1000 parties** : Consolidation (70-90% oscillations)
- **1000-4429 parties** : Convergence stable (80-90% plateau)
  
<img width="594" height="427" alt="Capture d&#39;écran 2026-02-26 214422" src="https://github.com/user-attachments/assets/653b1eb4-4c16-4425-befb-0e8da1942b4e" />

### Test en Mode Démonstration

Preuve que l'agent a vraiment appris (pas du hasard) :
- Après entraînement en mode "apprentissage désactivé"
- 383 parties supplémentaires
- 88.4% victoires cumulées
- **100% en fenêtre 50** (50 victoires d'affilée sans apprendre)

Cela prouve scientifiquement que l'apprentissage est solide et reproductible.


## Notes Techniques

- Python 3.8+
- Arcade pour l'interface graphique
- NumPy pour les calculs matriciels
- Pickle pour sérialisation de la Q-table
