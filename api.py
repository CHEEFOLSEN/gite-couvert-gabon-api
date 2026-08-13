from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import math
import os

# 1. Initialisation de l'application FastAPI
app = FastAPI(
    title="API Gîte & Couvert - Gabon 🇬🇦",
    description="API de géolocalisation pour trouver des services et hébergements à Libreville",
    version="1.0.0"
)

FICHIER_DONNEES = "data_lieux.json"

# --- MODÈLES DE DONNÉES (Pour la validation automatique) ---

class Lieu(BaseModel):
    nom: str
    categorie: str
    quartier: str
    repere: str
    telephone: str
    whatsapp: str
    latitude: float
    longitude: float

# --- OUTILS DE CALCUL & DONNÉES ---

def calculer_distance(lat1, lon1, lat2, lon2):
    """Calcul la distance en km entre deux points GPS (Formule de Haversine)."""
    R = 6371.0
    rad_lat1, rad_lon1 = math.radians(lat1), math.radians(lon1)
    rad_lat2, rad_lon2 = math.radians(lat2), math.radians(lon2)

    dlat = rad_lat2 - rad_lat1
    dlon = rad_lon2 - rad_lon1

    a = math.sin(dlat / 2)**2 + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(R * c, 2)

def charger_donnees():
    if os.path.exists(FICHIER_DONNEES):
        with open(FICHIER_DONNEES, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def sauvegarder_donnees(lieux):
    with open(FICHIER_DONNEES, "w", encoding="utf-8") as f:
        json.dump(lieux, f, ensure_ascii=False, indent=4)

# --- ROUTES DE L'API WEB (ENDPOINTS) ---

@app.get("/")
def message_accueil():
    """Route de bienvenue pour vérifier que le serveur tourne."""
    return {"status": "Succès", "message": "Bienvenue sur l'API Gîte & Couvert Gabon !"}


@app.get("/lieux")
def obtenir_tous_les_lieux():
    """Renvoie la liste complète de tous les lieux enregistrés."""
    lieux = charger_donnees()
    return {"total": len(lieux), "lieux": lieux}


@app.get("/proximite")
def obtenir_lieux_proches(latitude: float, longitude: float):
    """
    Renvoie les lieux triés du plus proche au plus éloigné par rapport
    aux coordonnées GPS fournies.
    Exemple de test : /proximite?latitude=0.4288&longitude=9.4310
    """
    lieux = charger_donnees()
    resultats = []

    for lieu in lieux:
        if "latitude" in lieu and "longitude" in lieu:
            dist = calculer_distance(latitude, longitude, lieu["latitude"], lieu["longitude"])
            # On crée une copie du lieu avec la distance ajoutée
            lieu_avec_dist = lieu.copy()
            lieu_avec_dist["distance_km"] = dist
            resultats.append(lieu_avec_dist)

    # Tri par la distance la plus petite
    resultats.sort(key=lambda x: x["distance_km"])
    return {"position_utilisateur": {"lat": latitude, "lon": longitude}, "resultats": resultats}


@app.post("/ajouter")
def ajouter_un_lieu(nouveau_lieu: Lieu):
    """Permet à une application mobile d'ajouter un nouveau lieu dans la base."""
    lieux = charger_donnees()

    data = nouveau_lieu.dict()
    data["id"] = len(lieux) + 1

    lieux.append(data)
    sauvegarder_donnees(lieux)

    return {"status": "Succès", "message": f"'{data['nom']}' a été ajouté !", "lieu": data}
