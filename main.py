import json
import math
import os

FICHIER_DONNEES = "data_lieux.json"

# --- CALCUL DE DISTANCE GPS (FORMULE DE HAVERSINE) ---

def calculer_distance(lat1, lon1, lat2, lon2):
    """Calcul la distance en kilomètres entre deux points GPS."""
    R = 6371.0  # Rayon moyen de la Terre en km

    # Conversion des degrés en radians
    rad_lat1 = math.radians(lat1)
    rad_lon1 = math.radians(lon1)
    rad_lat2 = math.radians(lat2)
    rad_lon2 = math.radians(lon2)

    # Différences de coordonnées
    dlat = rad_lat2 - rad_lat1
    dlon = rad_lon2 - rad_lon1

    # Formule mathématique de Haversine
    a = math.sin(dlat / 2)**2 + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return round(distance, 2)  # Arrondi à 2 décimales

# --- CHARGEMENT ET SAUVEGARDE DES DONNÉES ---

def charger_donnees():
    """Charge les lieux depuis le fichier JSON s'il existe."""
    if os.path.exists(FICHIER_DONNEES):
        with open(FICHIER_DONNEES, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        # Lieux par défaut à Libreville avec coordonnées GPS
        return [
            {
                "id": 1,
                "nom": "Pharmacie Mbolo",
                "categorie": "Santé",
                "quartier": "Centre-ville",
                "repere": "À l'intérieur du complexe Mbolo",
                "telephone": "+241 01 76 00 00",
                "whatsapp": "+241 07 00 00 01",
                "latitude": 0.3983,
                "longitude": 9.4442
            },
            {
                "id": 2,
                "nom": "Auberge de l'Aéroport",
                "categorie": "Hébergement",
                "quartier": "Akanda / Sablière",
                "repere": "Près du rond-point de l'aéroport",
                "telephone": "+241 06 00 00 02",
                "whatsapp": "+241 06 00 00 02",
                "latitude": 0.4583,
                "longitude": 9.4122
            }
        ]

def sauvegarder_donnees():
    """Enregistre la liste dans le fichier JSON."""
    with open(FICHIER_DONNEES, "w", encoding="utf-8") as f:
        json.dump(lieux, f, ensure_ascii=False, indent=4)

lieux = charger_donnees()

# --- FONCTIONS DU SYSTÈME ---

def afficher_lieu(lieu, user_lat=None, user_lon=None):
    print(f"\n📍 {lieu['nom']} [{lieu['categorie']}]")
    print(f"   🏠 Quartier : {lieu['quartier']}")
    print(f"   🗺️ Repère   : {lieu['repere']}")
    print(f"   📞 Tél      : {lieu['telephone']}")
    
    # Si la position de l'utilisateur est fournie, on affiche la distance en km
    if user_lat is not None and user_lon is not None and "latitude" in lieu and "longitude" in lieu:
        dist = calculer_distance(user_lat, user_lon, lieu["latitude"], lieu["longitude"])
        print(f"   📏 Distance : à {dist} km de vous")

def chercher_lieux_proches():
    print("\n--- TROUVER LES LIEUX LES PLUS PROCHES DE VOUS ---")
    try:
        user_lat = float(input("Entrez votre Latitude (ex pour Gué-Gué: 0.4288) : "))
        user_lon = float(input("Entrez votre Longitude (ex pour Gué-Gué: 9.4310) : "))
    except ValueError:
        print("❌ Coordonnées invalides. Veuillez saisir des nombres décimaux.")
        return

    # Calcul de la distance pour chaque lieu
    lieux_avec_distance = []
    for lieu in lieux:
        if "latitude" in lieu and "longitude" in lieu:
            d = calculer_distance(user_lat, user_lon, lieu["latitude"], lieu["longitude"])
            lieux_avec_distance.append((lieu, d))

    # Tri de la liste par la distance (du plus petit au plus grand)
    lieux_avec_distance.sort(key=lambda x: x[1])

    print(f"\n=== LIEUX LES PLUS PROCHES ===")
    for lieu, dist in lieux_avec_distance:
        afficher_lieu(lieu, user_lat, user_lon)

def ajouter_lieu():
    print("\n--- AJOUTER UN NOUVEAU LIEU AVEC COORDONNÉES GPS ---")
    nom = input("Nom du lieu : ")
    categorie = input("Catégorie (Santé / Hébergement / Restauration / Ecole) : ")
    quartier = input("Quartier/Zone : ")
    repere = input("Repère visuel précis : ")
    whatsapp = input("Numéro WhatsApp/Tél : ")
    
    try:
        lat = float(input("Latitude GPS (ex: 0.4123) : "))
        lon = float(input("Longitude GPS (ex: 9.4567) : "))
    except ValueError:
        print("Coordonnées GPS invalides, mises à 0 par défaut.")
        lat, lon = 0.0, 0.0

    nouveau_lieu = {
        "id": len(lieux) + 1,
        "nom": nom,
        "categorie": categorie,
        "quartier": quartier,
        "repere": repere,
        "telephone": whatsapp,
        "whatsapp": whatsapp,
        "latitude": lat,
        "longitude": lon
    }

    lieux.append(nouveau_lieu)
    sauvegarder_donnees()
    print(f"\n✅ '{nom}' a été ajouté avec ses coordonnées GPS !")

# --- MENU PRINCIPAL ---

while True:
    print("\n==================================")
    print("  🇬🇦 MON GÎTE & COUVERT - GABON  ")
    print("==================================")
    print("1. Rechercher des lieux à proximité (GPS)")
    print("2. Ajouter un nouveau lieu (avec GPS)")
    print("3. Voir tous les lieux")
    print("4. Quitter")

    choix = input("\nChoisissez une option (1, 2, 3 ou 4) : ")

    if choix == "1":
        chercher_lieux_proches()
    elif choix == "2":
        ajouter_lieu()
    elif choix == "3":
        print(f"\n--- LISTE DE TOUS LES LIEUX ({len(lieux)}) ---")
        for l in lieux:
            afficher_lieu(l)
    elif choix == "4":
        print("\nAu revoir et à bientôt !")
        break
    else:
        print("\nOption invalide, réessayez.")
