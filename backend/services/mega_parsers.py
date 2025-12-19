"""
🔧 MEGA PARSERS - Parsers pour toutes les MEGA_APIS
====================================================
Parsers spécifiques pour les 60+ APIs du mega_api_registry.
"""

import re
import json
import logging
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def clean_html(text: str) -> str:
    """Nettoie le HTML d'un texte."""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', str(text))
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def truncate(text: str, max_length: int = 400) -> str:
    """Tronque un texte."""
    if not text:
        return ""
    text = str(text)
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def safe_parse(data: Any) -> Any:
    """Parse JSON si c'est une string."""
    if isinstance(data, str):
        try:
            return json.loads(data)
        except:
            return {"raw": data}
    return data


# ══════════════════════════════════════════════════════════════════════════════
# FINANCE PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_coingecko(data: Any, query: str) -> List[Dict]:
    """Parse CoinGecko search results."""
    results = []
    try:
        data = safe_parse(data)
        coins = data.get("coins", [])
        for i, coin in enumerate(coins[:5]):
            results.append({
                "id": f"coingecko_{i}",
                "title": f"{coin.get('name', 'Crypto')} ({coin.get('symbol', '').upper()})",
                "url": f"https://www.coingecko.com/en/coins/{coin.get('id', '')}",
                "snippet": f"Crypto-monnaie: {coin.get('name', '')}. Symbol: {coin.get('symbol', '').upper()}. Rang de marché: #{coin.get('market_cap_rank', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "data",
                "provider": "CoinGecko",
                "raw_confidence": 0.85,
                "aggregator": "CoinGecko API"
            })
    except Exception as e:
        logger.debug(f"CoinGecko parser error: {e}")
    return results


def parse_coincap(data: Any, query: str) -> List[Dict]:
    """Parse CoinCap results."""
    results = []
    try:
        data = safe_parse(data)
        assets = data.get("data", [])
        for i, asset in enumerate(assets[:5]):
            price = float(asset.get("priceUsd", 0))
            change = float(asset.get("changePercent24Hr", 0))
            results.append({
                "id": f"coincap_{i}",
                "title": f"{asset.get('name', 'Crypto')} ({asset.get('symbol', '')})",
                "url": f"https://coincap.io/assets/{asset.get('id', '')}",
                "snippet": f"Prix: ${price:,.2f} USD. Variation 24h: {change:+.2f}%. Volume: ${float(asset.get('volumeUsd24Hr', 0)):,.0f}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "data",
                "provider": "CoinCap",
                "raw_confidence": 0.85,
                "aggregator": "CoinCap API"
            })
    except Exception as e:
        logger.debug(f"CoinCap parser error: {e}")
    return results


def parse_exchangerate(data: Any, query: str) -> List[Dict]:
    """Parse Exchange Rate API."""
    results = []
    try:
        data = safe_parse(data)
        rates = data.get("rates", {})
        base = data.get("base", "USD")
        
        # Retourner les principales devises
        main_currencies = ["EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "ILS"]
        for currency in main_currencies:
            if currency in rates:
                results.append({
                    "id": f"exchange_{currency}",
                    "title": f"Taux de change {base}/{currency}",
                    "url": "https://www.exchangerate-api.com/",
                    "snippet": f"1 {base} = {rates[currency]:.4f} {currency}. Date: {data.get('date', 'aujourdhui')}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "data",
                    "provider": "Exchange Rate API",
                    "raw_confidence": 0.90,
                    "aggregator": "ExchangeRate API"
                })
    except Exception as e:
        logger.debug(f"ExchangeRate parser error: {e}")
    return results


def parse_alpha_vantage(data: Any, query: str) -> List[Dict]:
    """Parse Alpha Vantage symbol search."""
    results = []
    try:
        data = safe_parse(data)
        matches = data.get("bestMatches", [])
        for i, match in enumerate(matches[:5]):
            results.append({
                "id": f"alphavantage_{i}",
                "title": f"{match.get('2. name', 'Stock')} ({match.get('1. symbol', '')})",
                "url": f"https://www.alphavantage.co/",
                "snippet": f"Action: {match.get('2. name', '')}. Symbole: {match.get('1. symbol', '')}. Type: {match.get('3. type', '')}. Région: {match.get('4. region', '')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "data",
                "provider": "Alpha Vantage",
                "raw_confidence": 0.80,
                "aggregator": "Alpha Vantage API"
            })
    except Exception as e:
        logger.debug(f"Alpha Vantage parser error: {e}")
    return results


def parse_world_bank(data: Any, query: str) -> List[Dict]:
    """Parse World Bank API."""
    results = []
    try:
        data = safe_parse(data)
        if isinstance(data, list) and len(data) > 1:
            records = data[1] if isinstance(data[1], list) else []
            for i, record in enumerate(records[:5]):
                if record:
                    results.append({
                        "id": f"worldbank_{i}",
                        "title": f"{record.get('country', {}).get('value', 'Pays')} - PIB",
                        "url": "https://data.worldbank.org/",
                        "snippet": f"Pays: {record.get('country', {}).get('value', 'N/A')}. Année: {record.get('date', 'N/A')}. Valeur: {record.get('value', 'N/A')}.",
                        "timestamp": datetime.now().isoformat(),
                        "source_type": "data",
                        "provider": "World Bank",
                        "raw_confidence": 0.92,
                        "aggregator": "World Bank API"
                    })
    except Exception as e:
        logger.debug(f"World Bank parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# WEATHER PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_open_meteo(data: Any, query: str) -> List[Dict]:
    """Parse Open-Meteo geocoding results."""
    results = []
    try:
        data = safe_parse(data)
        locations = data.get("results", [])
        for i, loc in enumerate(locations[:3]):
            results.append({
                "id": f"openmeteo_{i}",
                "title": f"Météo: {loc.get('name', query)}",
                "url": f"https://open-meteo.com/",
                "snippet": f"Localisation: {loc.get('name', '')}, {loc.get('country', '')}. Coordonnées: {loc.get('latitude', 'N/A')}°N, {loc.get('longitude', 'N/A')}°E. Altitude: {loc.get('elevation', 'N/A')}m.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "data",
                "provider": "Open-Meteo",
                "raw_confidence": 0.85,
                "aggregator": "Open-Meteo API"
            })
    except Exception as e:
        logger.debug(f"Open-Meteo parser error: {e}")
    return results


def parse_air_quality(data: Any, query: str) -> List[Dict]:
    """Parse WAQI Air Quality results."""
    results = []
    try:
        data = safe_parse(data)
        stations = data.get("data", [])
        for i, station in enumerate(stations[:3]):
            if isinstance(station, dict):
                results.append({
                    "id": f"airquality_{i}",
                    "title": f"Qualité de l'air: {station.get('station', {}).get('name', query)}",
                    "url": station.get("station", {}).get("url", "https://waqi.info/"),
                    "snippet": f"Station: {station.get('station', {}).get('name', 'N/A')}. AQI: {station.get('aqi', 'N/A')}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "data",
                    "provider": "WAQI",
                    "raw_confidence": 0.85,
                    "aggregator": "WAQI API"
                })
    except Exception as e:
        logger.debug(f"Air Quality parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# ENTERTAINMENT PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_tvmaze(data: Any, query: str) -> List[Dict]:
    """Parse TVMaze show search."""
    results = []
    try:
        data = safe_parse(data)
        if isinstance(data, list):
            for i, item in enumerate(data[:5]):
                show = item.get("show", item)
                genres = ", ".join(show.get("genres", [])[:3]) or "N/A"
                results.append({
                    "id": f"tvmaze_{i}",
                    "title": show.get("name", "Série TV"),
                    "url": show.get("url", "https://www.tvmaze.com/"),
                    "snippet": f"Série TV: {show.get('name', '')}. Genres: {genres}. Note: {show.get('rating', {}).get('average', 'N/A')}/10. Status: {show.get('status', 'N/A')}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "web",
                    "provider": "TVMaze",
                    "raw_confidence": 0.80,
                    "aggregator": "TVMaze API"
                })
    except Exception as e:
        logger.debug(f"TVMaze parser error: {e}")
    return results


def parse_itunes(data: Any, query: str) -> List[Dict]:
    """Parse iTunes search results."""
    results = []
    try:
        data = safe_parse(data)
        items = data.get("results", [])
        for i, item in enumerate(items[:5]):
            kind = item.get("kind", item.get("wrapperType", ""))
            results.append({
                "id": f"itunes_{i}",
                "title": item.get("trackName", item.get("collectionName", "Media")),
                "url": item.get("trackViewUrl", item.get("collectionViewUrl", "https://itunes.apple.com/")),
                "snippet": f"{kind.capitalize()}: {item.get('trackName', item.get('collectionName', ''))}. Artiste: {item.get('artistName', 'N/A')}. Genre: {item.get('primaryGenreName', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "iTunes",
                "raw_confidence": 0.75,
                "aggregator": "iTunes API"
            })
    except Exception as e:
        logger.debug(f"iTunes parser error: {e}")
    return results


def parse_musicbrainz(data: Any, query: str) -> List[Dict]:
    """Parse MusicBrainz artist search."""
    results = []
    try:
        data = safe_parse(data)
        artists = data.get("artists", [])
        for i, artist in enumerate(artists[:5]):
            results.append({
                "id": f"musicbrainz_{i}",
                "title": artist.get("name", "Artiste"),
                "url": f"https://musicbrainz.org/artist/{artist.get('id', '')}",
                "snippet": f"Artiste: {artist.get('name', '')}. Type: {artist.get('type', 'N/A')}. Pays: {artist.get('country', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "MusicBrainz",
                "raw_confidence": 0.80,
                "aggregator": "MusicBrainz API"
            })
    except Exception as e:
        logger.debug(f"MusicBrainz parser error: {e}")
    return results


def parse_gutenberg(data: Any, query: str) -> List[Dict]:
    """Parse Project Gutenberg results."""
    results = []
    try:
        data = safe_parse(data)
        books = data.get("results", [])
        for i, book in enumerate(books[:5]):
            authors = ", ".join([a.get("name", "") for a in book.get("authors", [])[:2]]) or "Inconnu"
            results.append({
                "id": f"gutenberg_{i}",
                "title": book.get("title", "Livre"),
                "url": f"https://www.gutenberg.org/ebooks/{book.get('id', '')}",
                "snippet": f"Livre gratuit: {book.get('title', '')}. Auteur(s): {authors}. Téléchargements: {book.get('download_count', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "book",
                "provider": "Project Gutenberg",
                "raw_confidence": 0.85,
                "aggregator": "Gutenberg API"
            })
    except Exception as e:
        logger.debug(f"Gutenberg parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# FOOD PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_themealdb(data: Any, query: str) -> List[Dict]:
    """Parse TheMealDB results."""
    results = []
    try:
        data = safe_parse(data)
        meals = data.get("meals") or []
        for i, meal in enumerate(meals[:5]):
            results.append({
                "id": f"mealdb_{i}",
                "title": meal.get("strMeal", "Recette"),
                "url": f"https://www.themealdb.com/meal/{meal.get('idMeal', '')}",
                "snippet": f"Recette: {meal.get('strMeal', '')}. Catégorie: {meal.get('strCategory', 'N/A')}. Origine: {meal.get('strArea', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "TheMealDB",
                "raw_confidence": 0.80,
                "aggregator": "TheMealDB API"
            })
    except Exception as e:
        logger.debug(f"TheMealDB parser error: {e}")
    return results


def parse_thecocktaildb(data: Any, query: str) -> List[Dict]:
    """Parse TheCocktailDB results."""
    results = []
    try:
        data = safe_parse(data)
        drinks = data.get("drinks") or []
        for i, drink in enumerate(drinks[:5]):
            results.append({
                "id": f"cocktaildb_{i}",
                "title": drink.get("strDrink", "Cocktail"),
                "url": f"https://www.thecocktaildb.com/drink/{drink.get('idDrink', '')}",
                "snippet": f"Cocktail: {drink.get('strDrink', '')}. Catégorie: {drink.get('strCategory', 'N/A')}. Verre: {drink.get('strGlass', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "TheCocktailDB",
                "raw_confidence": 0.75,
                "aggregator": "TheCocktailDB API"
            })
    except Exception as e:
        logger.debug(f"TheCocktailDB parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# SPORTS PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_thesportsdb(data: Any, query: str) -> List[Dict]:
    """Parse TheSportsDB team search."""
    results = []
    try:
        data = safe_parse(data)
        teams = data.get("teams") or []
        for i, team in enumerate(teams[:5]):
            results.append({
                "id": f"sportsdb_{i}",
                "title": team.get("strTeam", "Équipe"),
                "url": f"https://www.thesportsdb.com/team/{team.get('idTeam', '')}",
                "snippet": f"Équipe: {team.get('strTeam', '')}. Sport: {team.get('strSport', 'N/A')}. Ligue: {team.get('strLeague', 'N/A')}. Stade: {team.get('strStadium', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "TheSportsDB",
                "raw_confidence": 0.80,
                "aggregator": "TheSportsDB API"
            })
    except Exception as e:
        logger.debug(f"TheSportsDB parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# TECH PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_github(data: Any, query: str) -> List[Dict]:
    """Parse GitHub repository search."""
    results = []
    try:
        data = safe_parse(data)
        repos = data.get("items", [])
        for i, repo in enumerate(repos[:5]):
            results.append({
                "id": f"github_{i}",
                "title": repo.get("full_name", "Repo"),
                "url": repo.get("html_url", "https://github.com/"),
                "snippet": f"Repository: {repo.get('full_name', '')}. ⭐ {repo.get('stargazers_count', 0)} stars. Langage: {repo.get('language', 'N/A')}. {truncate(repo.get('description', ''), 150)}",
                "timestamp": repo.get("updated_at", datetime.now().isoformat())[:10],
                "source_type": "web",
                "provider": "GitHub",
                "raw_confidence": 0.85,
                "aggregator": "GitHub API"
            })
    except Exception as e:
        logger.debug(f"GitHub parser error: {e}")
    return results


def parse_stackoverflow(data: Any, query: str) -> List[Dict]:
    """Parse StackOverflow search."""
    results = []
    try:
        data = safe_parse(data)
        items = data.get("items", [])
        for i, item in enumerate(items[:5]):
            results.append({
                "id": f"stackoverflow_{i}",
                "title": clean_html(item.get("title", "Question")),
                "url": item.get("link", "https://stackoverflow.com/"),
                "snippet": f"Question StackOverflow. Score: {item.get('score', 0)}. Réponses: {item.get('answer_count', 0)}. Vues: {item.get('view_count', 0)}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "StackOverflow",
                "raw_confidence": 0.85,
                "aggregator": "StackExchange API"
            })
    except Exception as e:
        logger.debug(f"StackOverflow parser error: {e}")
    return results


def parse_npm(data: Any, query: str) -> List[Dict]:
    """Parse NPM package search."""
    results = []
    try:
        data = safe_parse(data)
        packages = data.get("objects", [])
        for i, pkg in enumerate(packages[:5]):
            package = pkg.get("package", {})
            results.append({
                "id": f"npm_{i}",
                "title": package.get("name", "Package NPM"),
                "url": package.get("links", {}).get("npm", f"https://www.npmjs.com/package/{package.get('name', '')}"),
                "snippet": f"Package NPM: {package.get('name', '')}. Version: {package.get('version', 'N/A')}. {truncate(package.get('description', ''), 150)}",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "NPM",
                "raw_confidence": 0.80,
                "aggregator": "NPM Registry"
            })
    except Exception as e:
        logger.debug(f"NPM parser error: {e}")
    return results


def parse_hackernews(data: Any, query: str) -> List[Dict]:
    """Parse Hacker News search results."""
    results = []
    try:
        data = safe_parse(data)
        hits = data.get("hits", [])
        for i, hit in enumerate(hits[:5]):
            results.append({
                "id": f"hackernews_{i}",
                "title": hit.get("title", "HN Post"),
                "url": hit.get("url", f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"),
                "snippet": f"Hacker News: {hit.get('title', '')}. Points: {hit.get('points', 0)}. Commentaires: {hit.get('num_comments', 0)}. Auteur: {hit.get('author', 'N/A')}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "web",
                "provider": "Hacker News",
                "raw_confidence": 0.80,
                "aggregator": "HN Algolia API"
            })
    except Exception as e:
        logger.debug(f"HackerNews parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# TOURISM PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_restcountries(data: Any, query: str) -> List[Dict]:
    """Parse REST Countries results."""
    results = []
    try:
        data = safe_parse(data)
        if isinstance(data, list):
            for i, country in enumerate(data[:3]):
                name = country.get("name", {}).get("common", "Pays")
                capitals = country.get("capital", ["N/A"])
                capital = capitals[0] if capitals else "N/A"
                results.append({
                    "id": f"restcountries_{i}",
                    "title": f"Pays: {name}",
                    "url": f"https://restcountries.com/",
                    "snippet": f"Pays: {name}. Capitale: {capital}. Population: {country.get('population', 'N/A'):,}. Région: {country.get('region', 'N/A')}. Langues: {', '.join(country.get('languages', {}).values())[:50]}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "data",
                    "provider": "REST Countries",
                    "raw_confidence": 0.90,
                    "aggregator": "REST Countries API"
                })
    except Exception as e:
        logger.debug(f"REST Countries parser error: {e}")
    return results


def parse_nominatim(data: Any, query: str) -> List[Dict]:
    """Parse OpenStreetMap Nominatim results."""
    results = []
    try:
        data = safe_parse(data)
        if isinstance(data, list):
            for i, place in enumerate(data[:3]):
                results.append({
                    "id": f"nominatim_{i}",
                    "title": place.get("display_name", "Lieu")[:100],
                    "url": f"https://www.openstreetmap.org/?mlat={place.get('lat', 0)}&mlon={place.get('lon', 0)}",
                    "snippet": f"Lieu: {place.get('display_name', '')[:150]}. Type: {place.get('type', 'N/A')}. Coordonnées: {place.get('lat', 'N/A')}°N, {place.get('lon', 'N/A')}°E.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "data",
                    "provider": "OpenStreetMap",
                    "raw_confidence": 0.85,
                    "aggregator": "Nominatim API"
                })
    except Exception as e:
        logger.debug(f"Nominatim parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# KNOWLEDGE PARSERS
# ══════════════════════════════════════════════════════════════════════════════

def parse_nasa(data: Any, query: str) -> List[Dict]:
    """Parse NASA Images API."""
    results = []
    try:
        data = safe_parse(data)
        items = data.get("collection", {}).get("items", [])
        for i, item in enumerate(items[:5]):
            item_data = item.get("data", [{}])[0]
            results.append({
                "id": f"nasa_{i}",
                "title": item_data.get("title", "NASA Image"),
                "url": item.get("href", "https://images.nasa.gov/"),
                "snippet": f"Image NASA: {item_data.get('title', '')}. {truncate(item_data.get('description', ''), 200)}",
                "timestamp": item_data.get("date_created", datetime.now().isoformat())[:10],
                "source_type": "data",
                "provider": "NASA",
                "raw_confidence": 0.92,
                "aggregator": "NASA Images API"
            })
    except Exception as e:
        logger.debug(f"NASA parser error: {e}")
    return results


def parse_europeana(data: Any, query: str) -> List[Dict]:
    """Parse Europeana cultural heritage results."""
    results = []
    try:
        data = safe_parse(data)
        items = data.get("items", [])
        for i, item in enumerate(items[:5]):
            title = item.get("title", ["Item"])[0] if item.get("title") else "Item"
            results.append({
                "id": f"europeana_{i}",
                "title": title,
                "url": item.get("guid", "https://www.europeana.eu/"),
                "snippet": f"Patrimoine culturel: {title}. Type: {item.get('type', 'N/A')}. Fournisseur: {item.get('dataProvider', ['N/A'])[0] if item.get('dataProvider') else 'N/A'}.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "data",
                "provider": "Europeana",
                "raw_confidence": 0.85,
                "aggregator": "Europeana API"
            })
    except Exception as e:
        logger.debug(f"Europeana parser error: {e}")
    return results


def parse_dbpedia(data: Any, query: str) -> List[Dict]:
    """Parse DBpedia Lookup results."""
    results = []
    try:
        data = safe_parse(data)
        docs = data.get("docs", [])
        for i, doc in enumerate(docs[:5]):
            label = doc.get("label", [query])[0] if doc.get("label") else query
            results.append({
                "id": f"dbpedia_{i}",
                "title": label,
                "url": doc.get("resource", [f"https://dbpedia.org/resource/{query}"])[0],
                "snippet": f"DBpedia: {label}. {truncate(doc.get('comment', [''])[0] if doc.get('comment') else '', 200)}",
                "timestamp": datetime.now().isoformat(),
                "source_type": "encyclopedia",
                "provider": "DBpedia",
                "raw_confidence": 0.82,
                "aggregator": "DBpedia Lookup"
            })
    except Exception as e:
        logger.debug(f"DBpedia parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# HEALTH PARSERS (Additionnels)
# ══════════════════════════════════════════════════════════════════════════════

def parse_rxnorm(data: Any, query: str) -> List[Dict]:
    """Parse RxNorm drug results."""
    results = []
    try:
        data = safe_parse(data)
        drugs = data.get("drugGroup", {}).get("conceptGroup", [])
        for group in drugs[:3]:
            for i, drug in enumerate(group.get("conceptProperties", [])[:3]):
                results.append({
                    "id": f"rxnorm_{drug.get('rxcui', i)}",
                    "title": drug.get("name", "Médicament"),
                    "url": f"https://mor.nlm.nih.gov/RxNav/search?searchBy=RXCUI&searchTerm={drug.get('rxcui', '')}",
                    "snippet": f"Médicament: {drug.get('name', '')}. RxCUI: {drug.get('rxcui', 'N/A')}. Synonyme: {drug.get('synonym', 'N/A')}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "official",
                    "provider": "RxNorm (NIH)",
                    "raw_confidence": 0.90,
                    "aggregator": "RxNorm API"
                })
    except Exception as e:
        logger.debug(f"RxNorm parser error: {e}")
    return results


def parse_mesh(data: Any, query: str) -> List[Dict]:
    """Parse MeSH (Medical Subject Headings) results."""
    results = []
    try:
        data = safe_parse(data)
        if isinstance(data, list):
            for i, term in enumerate(data[:5]):
                results.append({
                    "id": f"mesh_{i}",
                    "title": term.get("label", "Terme MeSH"),
                    "url": term.get("resource", "https://meshb.nlm.nih.gov/"),
                    "snippet": f"Terme médical MeSH: {term.get('label', '')}. URI: {term.get('resource', 'N/A')}.",
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "official",
                    "provider": "MeSH (NIH)",
                    "raw_confidence": 0.92,
                    "aggregator": "MeSH API"
                })
    except Exception as e:
        logger.debug(f"MeSH parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# FALLBACK PARSER
# ══════════════════════════════════════════════════════════════════════════════

def parse_generic(data: Any, query: str, api_name: str = "API") -> List[Dict]:
    """Parser générique pour APIs non reconnues."""
    results = []
    try:
        data = safe_parse(data)
        
        # Essayer de trouver une liste de résultats
        items = []
        for key in ["results", "data", "items", "hits", "records", "entries"]:
            if key in data and isinstance(data[key], list):
                items = data[key]
                break
        
        if not items and isinstance(data, list):
            items = data
        
        for i, item in enumerate(items[:5]):
            if isinstance(item, dict):
                # Chercher un titre
                title = None
                for title_key in ["title", "name", "label", "heading"]:
                    if title_key in item:
                        title = item[title_key]
                        break
                if not title:
                    title = f"Résultat {i+1} de {api_name}"
                
                # Chercher une URL
                url = None
                for url_key in ["url", "link", "href", "uri"]:
                    if url_key in item:
                        url = item[url_key]
                        break
                if not url:
                    url = ""
                
                # Chercher un snippet/description
                snippet = None
                for desc_key in ["description", "snippet", "summary", "abstract", "content"]:
                    if desc_key in item:
                        snippet = item[desc_key]
                        break
                if not snippet:
                    snippet = f"Résultat de {api_name}."
                
                results.append({
                    "id": f"{api_name.lower()}_{i}",
                    "title": str(title)[:200] if title else f"Résultat {api_name}",
                    "url": str(url) if url else "",
                    "snippet": truncate(clean_html(str(snippet)), 300),
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "web",
                    "provider": api_name,
                    "raw_confidence": 0.60,
                    "aggregator": f"{api_name} API"
                })
    except Exception as e:
        logger.debug(f"Generic parser error for {api_name}: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# DISPATCHER
# ══════════════════════════════════════════════════════════════════════════════

MEGA_PARSERS = {
    # Finance
    "coingecko": parse_coingecko,
    "coincap": parse_coincap,
    "exchangerate": parse_exchangerate,
    "alpha_vantage": parse_alpha_vantage,
    "world_bank": parse_world_bank,
    
    # Weather
    "open_meteo": parse_open_meteo,
    "air_quality": parse_air_quality,
    
    # Entertainment
    "tvmaze": parse_tvmaze,
    "itunes": parse_itunes,
    "musicbrainz": parse_musicbrainz,
    "gutenberg": parse_gutenberg,
    
    # Food
    "themealdb": parse_themealdb,
    "thecocktaildb": parse_thecocktaildb,
    
    # Sports
    "thesportsdb": parse_thesportsdb,
    
    # Tech
    "github": parse_github,
    "stackoverflow": parse_stackoverflow,
    "npm": parse_npm,
    "hackernews": parse_hackernews,
    
    # Tourism
    "restcountries": parse_restcountries,
    "nominatim": parse_nominatim,
    
    # Knowledge
    "nasa": parse_nasa,
    "europeana": parse_europeana,
    "dbpedia": parse_dbpedia,
    
    # Health
    "rxnorm": parse_rxnorm,
    "mesh": parse_mesh,
}


def parse_mega_api_response(api_name: str, data: Any, query: str) -> List[Dict]:
    """Dispatch vers le bon parser pour MEGA_APIS."""
    parser = MEGA_PARSERS.get(api_name)
    
    if parser:
        try:
            return parser(data, query)
        except Exception as e:
            logger.error(f"MEGA Parser error for {api_name}: {e}")
            return []
    else:
        # Parser générique
        return parse_generic(data, query, api_name)


__all__ = ["parse_mega_api_response", "MEGA_PARSERS"]
