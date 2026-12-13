
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime

# Tous les fichiers sont rangés à côté de ce script, quel que soit le dossier courant.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "cards.json")
HISTORY_FILE = os.path.join(BASE_DIR, "brain", "historique_v33.json")
RESULT_FILE = os.path.join(BASE_DIR, "brain", "resultat_v33.txt")

DECK = [
    "Archers",
    "Royal Recruits",
    "Inferno Dragon",
    "Dart Goblin",
    "Skeleton Army",
    "Firecracker",
    "Goblin Barrel",
    "Arrows"
]

COSTS = {
    "Archers": 3,
    "Royal Recruits": 7,
    "Inferno Dragon": 4,
    "Dart Goblin": 3,
    "Skeleton Army": 3,
    "Firecracker": 3,
    "Goblin Barrel": 3,
    "Arrows": 3
}

SUGGESTIONS = {
    "tank": [
        "Inferno Dragon",
        "Skeleton Army",
        "Royal Recruits"
    ],
    "air": [
        "Inferno Dragon",
        "Archers",
        "Firecracker",
        "Dart Goblin"
    ],
    "swarm": [
        "Arrows",
        "Firecracker"
    ],
    "sol": [
        "Royal Recruits",
        "Skeleton Army",
        "Archers"
    ],
    "building": [
        "Arrows"
    ]
}

ALIASES = {
    "tank": "tank",
    "char": "tank",
    "air": "air",
    "aerien": "air",
    "aérien": "air",
    "swarm": "swarm",
    "troupe": "swarm",
    "sol": "sol",
    "ground": "sol",
    "building": "building",
    "batiment": "building",
    "bâtiment": "building",
    "inconnu": "inconnu"
}


def load_cards():
    """Charge la base locale ou la recrée automatiquement depuis le deck intégré."""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        default_data = {"cards": [{"name": name, "elixirCost": cost}
                                  for name, cost in COSTS.items()]}
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(default_data, file, ensure_ascii=False, indent=2)
            print("Base de cartes créée automatiquement : data/cards.json")
        except OSError as error:
            print("Base locale indisponible, utilisation des coûts intégrés :", error)
            return {name.lower(): {"name": name, "elixirCost": cost}
                    for name, cost in COSTS.items()}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        cards = data.get("cards", []) if isinstance(data, dict) else []
        result = {}
        if isinstance(cards, list):
            for card in cards:
                if isinstance(card, dict) and card.get("name"):
                    result[str(card["name"]).lower()] = card
        elif isinstance(cards, dict):
            for name, card in cards.items():
                if isinstance(card, dict):
                    result[str(name).lower()] = card
        return result
    except (json.JSONDecodeError, OSError, AttributeError) as error:
        print("Base de cartes illisible, utilisation des coûts intégrés :", error)
        return {name.lower(): {"name": name, "elixirCost": cost}
                for name, cost in COSTS.items()}


def get_cost(name, cards):
    card = cards.get(name.lower())

    if card:
        cost = card.get("elixirCost")
        if isinstance(cost, (int, float)):
            return cost

    return COSTS.get(name)


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)
        return history if isinstance(history, list) else []

    except (json.JSONDecodeError, OSError):
        print("Historique illisible : un nouvel historique sera créé.")
        return []


def save_history(history):
    os.makedirs("brain", exist_ok=True)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=2)


def check_deck(cards):
    print("\n=== VERIFICATION DU DECK V33 ===")

    total = 0
    known = 0

    for name in DECK:
        cost = get_cost(name, cards)

        if cost is None:
            print("[?] " + name + " : coût inconnu")
        else:
            print("[OK] " + name + " : " + str(cost) + " élixirs")
            total += cost
            known += 1

    print("\nCartes vérifiées :", known, "/ 8")

    if known == 8:
        average = total / 8
        print("Moyenne d'élixir :", round(average, 2))
    else:
        average = None
        print("Moyenne incomplète.")

    return average


def normalize_category(value):
    value = value.strip().lower()
    return ALIASES.get(value, "inconnu")


def suggest_cards(category):
    print("\n=== CONSEILS STRATEGIQUES ===")

    candidates = SUGGESTIONS.get(category, [])
    available = [name for name in candidates if name in DECK]

    if available:
        print("Cartes de ton deck à examiner :")
        for name in available:
            print("- " + name)
    else:
        print("Aucune suggestion prédéfinie pour cette catégorie.")

    print("Attention : ces conseils sont indicatifs.")


def show_ranking(history):
    print("\n=== CLASSEMENT DES MENACES ===")

    counts = {}

    for entry in history:
        name = entry.get("card", "Inconnue")
        category = entry.get("type", "inconnu")

        if name not in counts:
            counts[name] = {"count": 0, "types": {}}

        counts[name]["count"] += 1
        counts[name]["types"][category] = (
            counts[name]["types"].get(category, 0) + 1
        )

    if not counts:
        print("Aucune menace enregistrée.")
        return

    ranking = sorted(
        counts.items(),
        key=lambda item: item[1]["count"],
        reverse=True
    )

    for index, (name, info) in enumerate(ranking, start=1):
        common_type = max(
            info["types"],
            key=info["types"].get
        )

        print(
            str(index) + ". " + name
            + " : " + str(info["count"]) + " rencontre(s)"
        )
        print("   Type le plus indiqué :", common_type)


def save_report(average, history):
    os.makedirs("brain", exist_ok=True)

    with open(RESULT_FILE, "w", encoding="utf-8") as file:
        file.write("ASSISTANT CLASH ROYALE V33\n")
        file.write("=========================\n")
        file.write("Deck : " + ", ".join(DECK) + "\n")
        file.write("Moyenne d'élixir : " + str(average) + "\n")
        file.write("\nHistorique des menaces :\n")

        for entry in history:
            file.write(
                "- " + entry.get("card", "?")
                + " (" + entry.get("type", "?") + ")"
                + " - " + entry.get("date", "?") + "\n"
            )

    print("\nRésultat sauvegardé :", RESULT_FILE)



# Matchups indicatifs construits à partir des rôles des cartes du deck.
# Le score est une aide à la décision, pas une prédiction garantie.
COUNTERS = {
    "tank": {
        "Inferno Dragon": (5, "Dégâts croissants contre les unités à beaucoup de points de vie"),
        "Skeleton Army": (4, "Entoure une cible terrestre si elle n'a pas de dégâts de zone"),
        "Royal Recruits": (2, "Peuvent ralentir et répartir la défense")
    },
    "air": {
        "Inferno Dragon": (5, "Cible les unités aériennes"),
        "Archers": (4, "Défense aérienne à distance"),
        "Firecracker": (4, "Dégâts de zone à distance"),
        "Dart Goblin": (3, "Tire rapidement à distance")
    },
    "swarm": {
        "Arrows": (5, "Sort de zone adapté aux petites troupes"),
        "Firecracker": (4, "Dégâts de zone"),
        "Royal Recruits": (2, "Peuvent contenir plusieurs troupes")
    },
    "sol": {
        "Skeleton Army": (4, "Nombreuses unités terrestres pour encercler"),
        "Royal Recruits": (4, "Défense terrestre répartie"),
        "Firecracker": (3, "Soutien à distance avec dégâts de zone"),
        "Archers": (3, "Soutien à distance")
    },
    "building": {
        "Arrows": (1, "Peuvent toucher certaines unités autour du bâtiment, mais ne détruisent pas efficacement les bâtiments")
    }
}

THREAT_ALIASES = {
    "mega knight": "tank", "megachevalier": "tank", "pekka": "tank", "p e k k a": "tank",
    "golem": "tank", "giant": "tank", "géant": "tank",
    "balloon": "air", "ballon": "air", "lava hound": "air", "molosse de lave": "air",
    "minion horde": "air", "horde de gargouilles": "air",
    "skeleton army": "swarm", "armée de squelettes": "swarm",
    "goblin gang": "swarm", "gang de gobelins": "swarm",
    "barbarian barrel": "swarm", "armée": "swarm",
    "witch": "sol", "sorcière": "sol", "valkyrie": "sol",
    "hog rider": "sol", "chevaucheur de cochon": "sol",
    "inferno tower": "building", "tour de l'enfer": "building",
    "cannon": "building", "canon": "building", "tesla": "building"
}


def classify_threat(name, supplied_type=""):
    """Utilise le type fourni, sinon quelques noms connus."""
    explicit = normalize_category(supplied_type) if supplied_type else "inconnu"
    if explicit != "inconnu":
        return explicit
    key = name.strip().lower().replace(".", "").replace("’", "'")
    return THREAT_ALIASES.get(key, "inconnu")


def analyze_deck():
    print("\n=== ANALYSE DU DECK V33 ===")
    roles = {
        "Défense aérienne": ["Inferno Dragon", "Archers", "Firecracker", "Dart Goblin"],
        "Défense terrestre": ["Royal Recruits", "Skeleton Army", "Archers"],
        "Dégâts de zone / essaims": ["Arrows", "Firecracker"],
        "Pression offensive": ["Goblin Barrel", "Dart Goblin"]
    }
    for role, cards in roles.items():
        print(role + " : " + ", ".join(cards))
    print("Moyenne d'élixir : vérifie-la avec l'option 1.")
    print("Analyse basée sur les rôles attribués aux cartes, sans lecture du combat en direct.")


def recommend_counter(name, category):
    print("\n=== MEILLEURE RÉPONSE INDICATIVE ===")
    inferred = classify_threat(name, category)
    if inferred == "inconnu":
        print("Type non reconnu automatiquement.")
        print("Choisis un type connu (tank, air, swarm, sol, building) pour obtenir un conseil.")
        return

    options = COUNTERS.get(inferred, {})
    if not options:
        print("Aucune recommandation disponible pour ce type.")
        return

    ranked = sorted(options.items(), key=lambda item: item[1][0], reverse=True)
    print("Menace :", name)
    print("Catégorie :", inferred)
    print("Cartes conseillées, du score le plus élevé au plus faible :")
    for card, (score, reason) in ranked:
        print(f"- {card} | score {score}/5 | {reason}")
    print("Attention : adapte le placement, le niveau des cartes et l'élixir disponible.")


def show_statistics(history):
    print("\n=== STATISTIQUES V33 ===")
    if not history:
        print("Aucune rencontre enregistrée.")
        return
    total = len(history)
    by_type = {}
    by_card = {}
    for entry in history:
        category = entry.get("type", "inconnu")
        card = entry.get("card", "Inconnue")
        by_type[category] = by_type.get(category, 0) + 1
        by_card[card] = by_card.get(card, 0) + 1
    print("Rencontres enregistrées :", total)
    print("Par catégorie :")
    for category, count in sorted(by_type.items(), key=lambda x: x[1], reverse=True):
        print(f"- {category} : {count}")
    print("Carte la plus rencontrée :", max(by_card, key=by_card.get))



def record_threat(history):
    print("\n=== ENREGISTRER UNE MENACE ===")
    card_name = input("Nom de la carte adverse : ").strip()
    if not card_name:
        print("Aucun nom saisi. Enregistrement annulé.")
        return

    print("Types : tank, air, swarm, sol, building, inconnu")
    category_input = input("Type de menace : ").strip()
    category = normalize_category(category_input)
    if category == "inconnu" and category_input.lower() not in ("inconnu", ""):
        print("Type non reconnu : menace classée comme 'inconnu'.")

    history.append({
        "card": card_name,
        "type": category,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    save_history(history)
    print("Menace enregistrée.")


def show_menu():
    print("\n========== MENU PRINCIPAL V33 ==========")
    print("1. Vérifier le deck et la moyenne d'élixir")
    print("2. Enregistrer une menace adverse")
    print("3. Conseils selon le type de menace")
    print("4. Classement des menaces")
    print("5. Sauvegarder le rapport")
    print("6. Analyser les rôles du deck")
    print("7. Recommandation ciblée contre une carte")
    print("8. Statistiques des rencontres")
    print("0. Quitter")


def main():
    print("\n=== ASSISTANT CLASH ROYALE V33 ===")
    cards = load_cards()
    history = load_history()
    average = check_deck(cards)

    while True:
        show_menu()
        choice = input("Ton choix : ").strip()

        if choice == "1":
            average = check_deck(cards)
        elif choice == "2":
            record_threat(history)
        elif choice == "3":
            print("\nTypes : tank, air, swarm, sol, building")
            category = normalize_category(input("Type de menace : "))
            suggest_cards(category)
        elif choice == "4":
            show_ranking(history)
        elif choice == "5":
            save_report(average, history)
        elif choice == "6":
            analyze_deck()
        elif choice == "7":
            threat_name = input("Nom de la carte adverse : ").strip()
            category_input = input("Type (Entrée pour détection automatique) : ").strip()
            recommend_counter(threat_name, category_input)
        elif choice == "8":
            show_statistics(history)
        elif choice == "0":
            save_history(history)
            save_report(average, history)
            print("Assistant V33 arrêté.")
            break
        else:
            print("Choix invalide. Choisis une option du menu.")



def analyze_live_text(text):
    """Analyse les noms de cartes détectés par OCR. L'OCR ne reconnaît pas l'illustration."""
    normalized = (text or "").lower()
    found = []
    for card_name, category in THREAT_ALIASES.items():
        if card_name in normalized and card_name not in found:
            found.append(card_name)

    if not found:
        return {
            "status": "no_card_name_detected",
            "message": "Aucun nom de carte lisible détecté. L'OCR ne peut pas identifier une carte à partir de son illustration seule.",
            "detected": [],
            "recommendations": []
        }

    results = []
    seen_categories = set()
    for name in found:
        category = THREAT_ALIASES[name]
        if category in seen_categories:
            continue
        seen_categories.add(category)
        ranked = sorted(COUNTERS.get(category, {}).items(),
                        key=lambda item: item[1][0], reverse=True)
        results.append({
            "threat": name,
            "category": category,
            "recommendations": [
                {"card": card, "score": score, "reason": reason}
                for card, (score, reason) in ranked
            ]
        })

    return {
        "status": "ok",
        "message": "Conseils indicatifs basés sur les mots reconnus à l'écran.",
        "detected": found,
        "recommendations": results
    }


class LiveAPIHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/analyze":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            result = analyze_live_text(payload.get("text", ""))
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as error:
            body = json.dumps({"status": "error", "message": str(error)}).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, format, *args):
        return


def run_live_server():
    server = HTTPServer(("127.0.0.1", 8765), LiveAPIHandler)
    print("API V33 active sur http://127.0.0.1:8765")
    print("Laisse Termux ouvert pendant l'utilisation de l'application compagnon.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt de l'API V33.")
    finally:
        server.server_close()



if __name__ == "__main__":
    if "--server" in sys.argv:
        run_live_server()
    else:
        main()
