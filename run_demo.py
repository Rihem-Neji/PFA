from intelligent_symptom_selector import IntelligentSymptomSelector
import numpy as np

def main():
    print("🚀 Démarrage du sélecteur intelligent de symptômes (console)...\n")
    selector = IntelligentSymptomSelector()

    # === Phase 1 : Questions statiques ===
    print("Q1: Où ressentez-vous principalement les symptômes ?")
    print("1=head  2=abdomen  3=chest  4=limbs  5=psycho")
    zone_choice = input("Votre choix (1-5): ").strip()
    zone_map = {"1":"head", "2":"abdomen", "3":"chest", "4":"limbs", "5":"psycho"}
    current_zone = zone_map.get(zone_choice, "head")

    subzone = None
    if current_zone in ["head", "limbs"]:
        print(f"\nSous-zone pour {current_zone} ?")
        if current_zone == "head":
            print("1=eye  2=ear  3=lips")
        else:
            print("1=arms  2=legs")
        sub_choice = input("Sous-zone (1-3 ou Entrée pour sauter): ").strip()
        sub_map = {"1":"eye","2":"ear","3":"lips"} if current_zone=="head" else {"1":"arms","2":"legs"}
        subzone = sub_map.get(sub_choice)

    print(f"\n✅ Zone principale : {current_zone} {subzone or ''}\n")

    # Phase 1 : Symptômes de la zone
    print(f"Phase 1 → Symptômes liés à la zone {current_zone}...")
    zone_syms = selector.get_zone_symptoms(current_zone, subzone)
    for i, sym in enumerate(zone_syms[:8]):  # max 8
        ans = input(f"Q{i+1}: Avez-vous '{sym}' ? (1=oui / 0=non): ").strip()
        selector.add_symptom(sym, int(ans) if ans in ['0','1'] else 0)

    # Phase 2 : Suggestions intelligentes (boucle)
    print("\nPhase 2 → Suggestions intelligentes (tape 'stop' pour arrêter)")
    while len(selector.known) < 25:
        suggestions = selector.suggest_next_symptoms(current_zone, subzone, n=5)
        print(f"\nSuggestions ({len(selector.known)}/{25} symptômes déjà saisis):")
        for i, s in enumerate(suggestions, 1):
            ans = input(f"  {i}. {s} ? (1=oui / 0=non / stop): ").strip().lower()
            if ans == "stop":
                break
            selector.add_symptom(s, int(ans) if ans in ['0','1'] else 0)
        else:
            continue
        break

    # Vecteur final
    vector = selector.get_final_vector()
    print("\n✅ Vecteur final prêt pour CatBoost (shape):", vector.shape)
    print("Exemple 10 premiers symptômes:", vector[:10])

    # Option : sauvegarder pour tes modèles
    np.save("vector_final.npy", vector)
    print("✅ Vecteur sauvegardé dans vector_final.npy")

if __name__ == "__main__":
    main()