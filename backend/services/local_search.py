"""
📍 LOCAL SEARCH SERVICE
========================
Détection de localisation + enrichissement des recherches locales.

Fonctionnalités:
1. Détection ville via IP
2. Détection de requêtes locales (restaurant, pharmacie, etc.)
3. Recherche de lieux via OpenStreetMap/Nominatim
"""

import httpx
import asyncio
import logging
from typing import Dict, List, Optional, Any
from functools import lru_cache
import re

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# MOTS-CLÉS LOCAUX - Déclencheurs de recherche locale
# ═══════════════════════════════════════════════════════════════════════════════

LOCAL_KEYWORDS = {
    # Commerces
    "restaurant", "resto", "café", "cafe", "bar", "pub", "brasserie", "pizzeria",
    "boulangerie", "patisserie", "pâtisserie", "supermarché", "supermarche",
    "épicerie", "epicerie", "magasin", "boutique", "librairie", "fleuriste",
    
    # Santé
    "pharmacie", "médecin", "medecin", "docteur", "hôpital", "hopital",
    "clinique", "dentiste", "kiné", "kine", "opticien", "laboratoire",
    "urgences", "sos médecin", "garde",
    
    # Services
    "banque", "poste", "bureau de poste", "mairie", "préfecture",
    "commissariat", "police", "pompiers", "garage", "station essence",
    "parking", "laverie", "pressing", "coiffeur", "salon",
    
    # Loisirs
    "cinéma", "cinema", "théâtre", "theatre", "musée", "musee",
    "parc", "jardin", "piscine", "salle de sport", "gym", "fitness",
    "bowling", "karting", "escape game", "concert", "spectacle",
    
    # Transport
    "gare", "métro", "metro", "bus", "tramway", "aéroport", "aeroport",
    "taxi", "uber", "vtc", "vélib", "velib", "station",
    
    # Hébergement
    "hôtel", "hotel", "auberge", "airbnb", "camping", "hébergement",
    
    # Éducation
    "école", "ecole", "collège", "college", "lycée", "lycee",
    "université", "universite", "fac", "crèche", "creche",
    
    # Indicateurs de proximité
    "près de", "pres de", "à côté", "a cote", "proche", "dans le coin",
    "autour", "aux alentours", "dans le quartier", "le plus proche",
    "ouvert", "ouvert maintenant", "24h", "nuit"
}

# Catégories OpenStreetMap pour chaque type de lieu
OSM_CATEGORIES = {
    "restaurant": ["amenity=restaurant", "amenity=fast_food", "amenity=cafe"],
    "cafe": ["amenity=cafe", "amenity=bar"],
    "bar": ["amenity=bar", "amenity=pub"],
    "pharmacie": ["amenity=pharmacy"],
    "medecin": ["amenity=doctors", "amenity=clinic"],
    "hopital": ["amenity=hospital"],
    "supermarche": ["shop=supermarket", "shop=convenience"],
    "boulangerie": ["shop=bakery"],
    "banque": ["amenity=bank", "amenity=atm"],
    "poste": ["amenity=post_office"],
    "cinema": ["amenity=cinema"],
    "parking": ["amenity=parking"],
    "hotel": ["tourism=hotel", "tourism=hostel"],
    "gare": ["railway=station", "public_transport=station"],
    "metro": ["railway=subway_entrance", "station=subway"],
}


# ═══════════════════════════════════════════════════════════════════════════════
# DÉTECTION DE LOCALISATION (IP)
# ═══════════════════════════════════════════════════════════════════════════════

async def detect_location_from_ip(client_ip: str = None) -> Dict[str, Any]:
    """
    Détecte la localisation approximative via l'IP.
    Utilise ip-api.com (gratuit, 45 req/min).
    
    Returns:
        {
            "city": "Paris",
            "region": "Île-de-France", 
            "country": "France",
            "lat": 48.8566,
            "lon": 2.3522,
            "timezone": "Europe/Paris"
        }
    """
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            # Si pas d'IP fournie, utiliser l'IP publique
            url = f"http://ip-api.com/json/{client_ip}" if client_ip else "http://ip-api.com/json/"
            
            response = await client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("status") == "success":
                    return {
                        "city": data.get("city", "Paris"),
                        "region": data.get("regionName", ""),
                        "country": data.get("country", "France"),
                        "country_code": data.get("countryCode", "FR"),
                        "lat": data.get("lat", 48.8566),
                        "lon": data.get("lon", 2.3522),
                        "timezone": data.get("timezone", "Europe/Paris"),
                        "source": "ip-api"
                    }
    except Exception as e:
        logger.warning(f"IP location detection failed: {e}")
    
    # Fallback Paris
    return {
        "city": "Paris",
        "region": "Île-de-France",
        "country": "France",
        "country_code": "FR",
        "lat": 48.8566,
        "lon": 2.3522,
        "timezone": "Europe/Paris",
        "source": "default"
    }


# ═══════════════════════════════════════════════════════════════════════════════
# DÉTECTION DE REQUÊTE LOCALE
# ═══════════════════════════════════════════════════════════════════════════════

def is_local_query(query: str) -> Dict[str, Any]:
    """
    Détecte si une requête nécessite des résultats locaux.
    
    Returns:
        {
            "is_local": True/False,
            "keywords_found": ["restaurant", "près de"],
            "category": "restaurant",
            "confidence": 0.8
        }
    """
    query_lower = query.lower()
    
    keywords_found = []
    category = None
    
    # Chercher les mots-clés locaux
    for keyword in LOCAL_KEYWORDS:
        if keyword in query_lower:
            keywords_found.append(keyword)
            
            # Déterminer la catégorie principale
            if not category:
                for cat, osmtags in OSM_CATEGORIES.items():
                    if keyword.startswith(cat) or cat in keyword:
                        category = cat
                        break
    
    # Chercher les noms de villes françaises courantes
    french_cities = [
        "paris", "lyon", "marseille", "toulouse", "nice", "nantes", "strasbourg",
        "montpellier", "bordeaux", "lille", "rennes", "reims", "saint-etienne",
        "toulon", "le havre", "grenoble", "dijon", "angers", "nîmes", "villeurbanne"
    ]
    
    city_mentioned = None
    for city in french_cities:
        if city in query_lower:
            keywords_found.append(city)
            city_mentioned = city.title()
    
    is_local = len(keywords_found) > 0
    confidence = min(1.0, len(keywords_found) * 0.4)
    
    return {
        "is_local": is_local,
        "keywords_found": keywords_found,
        "category": category,
        "city_mentioned": city_mentioned,
        "confidence": confidence
    }


# ═══════════════════════════════════════════════════════════════════════════════
# RECHERCHE LOCALE VIA NOMINATIM (OpenStreetMap)
# ═══════════════════════════════════════════════════════════════════════════════

async def search_local_places(
    query: str,
    lat: float = 48.8566,
    lon: float = 2.3522,
    limit: int = 5,
    radius_km: float = 5.0
) -> List[Dict[str, Any]]:
    """
    Recherche des lieux locaux via Nominatim (OpenStreetMap).
    
    Args:
        query: Terme de recherche (ex: "restaurant italien")
        lat, lon: Coordonnées du centre de recherche
        limit: Nombre max de résultats
        radius_km: Rayon de recherche en km
    
    Returns:
        [
            {
                "name": "Le Petit Bistrot",
                "address": "12 Rue de la Paix, 75002 Paris",
                "type": "restaurant",
                "lat": 48.8688,
                "lon": 2.3297,
                "distance_km": 0.5
            }
        ]
    """
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Nominatim search avec bounding box
            # Calcul approximatif du bounding box
            lat_delta = radius_km / 111  # ~111 km par degré de latitude
            lon_delta = radius_km / (111 * abs(48.8566))  # Correction pour la longitude
            
            # Nominatim API
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                "q": query,
                "format": "json",
                "addressdetails": 1,
                "limit": limit * 2,  # Demander plus pour filtrer
                "viewbox": f"{lon - lon_delta},{lat + lat_delta},{lon + lon_delta},{lat - lat_delta}",
                "bounded": 1,
                "accept-language": "fr"
            }
            
            headers = {
                "User-Agent": "WikiAsk/1.0 (contact@wikiask.io)"
            }
            
            response = await client.get(url, params=params, headers=headers)
            
            if response.status_code == 200:
                places = response.json()
                
                results = []
                for place in places[:limit]:
                    # Calculer la distance
                    place_lat = float(place.get("lat", 0))
                    place_lon = float(place.get("lon", 0))
                    distance = calculate_distance(lat, lon, place_lat, place_lon)
                    
                    # Extraire l'adresse
                    address_parts = place.get("address", {})
                    address = format_address(address_parts)
                    
                    results.append({
                        "name": place.get("name", place.get("display_name", "").split(",")[0]),
                        "address": address,
                        "full_address": place.get("display_name", ""),
                        "type": place.get("type", "lieu"),
                        "category": place.get("class", ""),
                        "lat": place_lat,
                        "lon": place_lon,
                        "distance_km": round(distance, 2),
                        "osm_id": place.get("osm_id"),
                        "source": "openstreetmap"
                    })
                
                # Trier par distance
                results.sort(key=lambda x: x["distance_km"])
                
                return results[:limit]
                
    except Exception as e:
        logger.error(f"Local search failed: {e}")
    
    return []


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcule la distance en km entre deux points (formule Haversine simplifiée)."""
    import math
    
    R = 6371  # Rayon de la Terre en km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def format_address(address_parts: Dict) -> str:
    """Formate une adresse à partir des composants Nominatim."""
    parts = []
    
    # Numéro + rue
    if address_parts.get("house_number"):
        parts.append(address_parts["house_number"])
    if address_parts.get("road"):
        parts.append(address_parts["road"])
    
    # Ville
    city = address_parts.get("city") or address_parts.get("town") or address_parts.get("village") or address_parts.get("municipality")
    if city:
        if address_parts.get("postcode"):
            parts.append(f"{address_parts['postcode']} {city}")
        else:
            parts.append(city)
    
    return ", ".join(parts) if parts else "Adresse non disponible"


# ═══════════════════════════════════════════════════════════════════════════════
# ENRICHISSEMENT DE REQUÊTE
# ═══════════════════════════════════════════════════════════════════════════════

async def enrich_query_with_local(
    query: str,
    client_ip: str = None
) -> Dict[str, Any]:
    """
    Enrichit une requête avec des informations locales si pertinent.
    
    Returns:
        {
            "original_query": "restaurant japonais",
            "enriched_query": "restaurant japonais Paris",
            "is_local": True,
            "location": {"city": "Paris", ...},
            "local_places": [...],
            "keywords_found": ["restaurant"]
        }
    """
    # 1. Vérifier si c'est une requête locale
    local_detection = is_local_query(query)
    
    if not local_detection["is_local"]:
        return {
            "original_query": query,
            "enriched_query": query,
            "is_local": False,
            "location": None,
            "local_places": [],
            "keywords_found": []
        }
    
    # 2. Détecter la localisation
    location = await detect_location_from_ip(client_ip)
    
    # 3. Si ville mentionnée dans la requête, l'utiliser
    if local_detection.get("city_mentioned"):
        city = local_detection["city_mentioned"]
    else:
        city = location["city"]
    
    # 4. Enrichir la requête
    enriched_query = query
    if city.lower() not in query.lower():
        enriched_query = f"{query} {city}"
    
    # 5. Rechercher des lieux locaux
    local_places = await search_local_places(
        query=query,
        lat=location["lat"],
        lon=location["lon"],
        limit=5
    )
    
    return {
        "original_query": query,
        "enriched_query": enriched_query,
        "is_local": True,
        "location": location,
        "local_places": local_places,
        "keywords_found": local_detection["keywords_found"],
        "category": local_detection.get("category")
    }


# ═══════════════════════════════════════════════════════════════════════════════
# FORMATAGE POUR AFFICHAGE
# ═══════════════════════════════════════════════════════════════════════════════

def format_local_results_markdown(places: List[Dict], city: str = "") -> str:
    """Formate les résultats locaux en Markdown pour l'affichage."""
    if not places:
        return ""
    
    output = [f"\n📍 **Résultats locaux{' à ' + city if city else ''}:**\n"]
    
    for i, place in enumerate(places, 1):
        name = place.get("name", "Lieu")
        address = place.get("address", "")
        distance = place.get("distance_km", 0)
        place_type = place.get("type", "")
        
        output.append(f"**{i}. {name}**")
        if address:
            output.append(f"   📫 {address}")
        if distance and distance > 0:
            output.append(f"   📏 ~{distance} km")
        output.append("")
    
    return "\n".join(output)


def format_local_results_for_ai(places: List[Dict], city: str = "") -> str:
    """Formate les résultats locaux pour le contexte AI."""
    if not places:
        return ""
    
    lines = [f"INFORMATIONS LOCALES ({city}):"]
    
    for place in places:
        name = place.get("name", "")
        address = place.get("address", "")
        distance = place.get("distance_km", 0)
        
        lines.append(f"- {name}: {address} ({distance} km)")
    
    return "\n".join(lines)
