#!/usr/bin/env python3
"""
Script utilitaire pour analyser les courbes d'apprentissage
Peut être lancé indépendamment du jeu pour visualiser les données

Utilisation:
    python3 analyze_learning.py
"""

from src.learning_tracker import LearningTracker
import sys


def main():
    print("\n" + "="*60)
    print("ANALYSEUR DE COURBES D'APPRENTISSAGE")
    print("="*60 + "\n")
    
    tracker = LearningTracker(window_size=50)
    
    # Essayer de charger les données existantes
    if tracker.load_from_json("learning_data.json"):
        print("✓ Données chargées avec succès!\n")
    else:
        print("✗ Aucune donnée trouvée.")
        print("  Lancez d'abord le jeu pour générer des données.\n")
        return
    
    # Afficher les statistiques
    tracker.print_statistics()
    
    # Générer les graphiques
    print("Génération des courbes d'apprentissage...")
    tracker.plot_learning_curves("learning_curves.png")
    print("\n✓ Done!")
    print("  Graphiques: learning_curves.png")
    print("  Données: learning_data.json\n")


if __name__ == '__main__':
    main()