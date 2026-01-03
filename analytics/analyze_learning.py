from src.learning_tracker import LearningTracker
import sys


def main():
    print("\n" + "="*60)
    print("ANALYSEUR DE COURBES D'APPRENTISSAGE")
    print("="*60 + "\n")
    
    tracker = LearningTracker(window_size=50)
    
    if tracker.load_from_json("learning_data.json"):
        print("Données chargées avec succès!\n")
    else:
        print("Aucune donnée trouvée.")
        print("Lancez d'abord le jeu pour générer des données.\n")
        return
    
    tracker.print_statistics()
    print("Génération des courbes d'apprentissage...")
    tracker.plot_learning_curves("learning_curves.png")
    print("\n✓ Done!")
    print("  Graphiques: learning_curves.png")
    print("  Données: learning_data.json\n")


if __name__ == '__main__':
    main()