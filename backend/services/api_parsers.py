"""
🔧 API PARSERS - Extraction Standardisée des Données
=====================================================
Chaque parser transforme la réponse brute d'une API en format uniforme.
Format de sortie obligatoire : {id, title, url, snippet, timestamp, source_type, provider, raw_confidence, aggregator}
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)


def clean_html(text: str) -> str:
    """Nettoie le HTML d'un texte."""
    if not text:
        return ""
    # Supprimer les tags HTML
    clean = re.sub(r'<[^>]+>', '', text)
    # Normaliser les espaces
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def truncate_snippet(text: str, max_length: int = 400) -> str:
    """Tronque un snippet à une longueur raisonnable."""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    # Couper à la dernière phrase complète
    truncated = text[:max_length]
    last_period = truncated.rfind('.')
    if last_period > max_length * 0.5:
        return truncated[:last_period + 1]
    return truncated + "..."


# ══════════════════════════════════════════════════════════════════════════════
# PARSERS ACADÉMIQUES
# ══════════════════════════════════════════════════════════════════════════════

def parse_pubmed(data: Dict, query: str) -> List[Dict]:
    """Parse PubMed eSearch results."""
    results = []
    try:
        id_list = data.get("esearchresult", {}).get("idlist", [])
        count = data.get("esearchresult", {}).get("count", "0")
        
        for i, pmid in enumerate(id_list[:10]):
            results.append({
                "id": f"pubmed_{pmid}",
                "title": f"PubMed Article {pmid}",
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "snippet": f"Article scientifique PubMed (PMID: {pmid}). Parmi {count} résultats pour '{query}'.",
                "timestamp": datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "PubMed (NIH)",
                "aggregator": "PubMed API",
                "raw_confidence": 0.90,
                "metadata": {"pmid": pmid, "total_results": count}
            })
    except Exception as e:
        logger.error(f"PubMed parser error: {e}")
    return results


def parse_semantic_scholar(data: Dict, query: str) -> List[Dict]:
    """Parse Semantic Scholar results."""
    results = []
    try:
        papers = data.get("data", [])
        for i, paper in enumerate(papers[:10]):
            title = paper.get("title", "Article")
            abstract = paper.get("abstract") or ""
            year = paper.get("year")
            authors = paper.get("authors", [])
            author_str = ", ".join([a.get("name", "") for a in authors[:3]]) if authors else "N/A"
            citations = paper.get("citationCount", 0)
            
            snippet = truncate_snippet(clean_html(abstract)) if abstract else f"Article académique ({year}). Auteurs: {author_str}. Citations: {citations}."
            
            results.append({
                "id": f"semantic_{i}",
                "title": title[:200],
                "url": paper.get("url") or f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}",
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "Semantic Scholar",
                "aggregator": "Semantic Scholar API",
                "raw_confidence": min(0.95, 0.7 + (citations / 1000) * 0.25),
                "metadata": {"year": year, "authors": author_str, "citations": citations}
            })
    except Exception as e:
        logger.error(f"Semantic Scholar parser error: {e}")
    return results


def parse_crossref(data: Dict, query: str) -> List[Dict]:
    """Parse CrossRef results."""
    results = []
    try:
        items = data.get("message", {}).get("items", [])
        for i, item in enumerate(items[:10]):
            title_list = item.get("title", [])
            title = title_list[0] if title_list else "Article"
            
            # Extraire année
            pub_date = item.get("published", {}).get("date-parts", [[None]])
            year = pub_date[0][0] if pub_date and pub_date[0] else None
            
            # Auteurs
            authors = item.get("author", [])
            author_str = ", ".join([f"{a.get('family', '')}" for a in authors[:3]]) if authors else "N/A"
            
            # DOI
            doi = item.get("DOI", "")
            url = f"https://doi.org/{doi}" if doi else item.get("URL", "")
            
            # Publisher
            publisher = item.get("publisher", "N/A")
            
            snippet = f"Article scientifique. Auteurs: {author_str}. Éditeur: {publisher}. DOI: {doi}."
            
            results.append({
                "id": f"crossref_{i}",
                "title": title[:200],
                "url": url,
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "CrossRef",
                "aggregator": "CrossRef API",
                "raw_confidence": 0.85,
                "metadata": {"year": year, "authors": author_str, "doi": doi, "publisher": publisher}
            })
    except Exception as e:
        logger.error(f"CrossRef parser error: {e}")
    return results


def parse_arxiv(data: str, query: str) -> List[Dict]:
    """Parse ArXiv Atom feed (XML)."""
    results = []
    try:
        # Simple regex extraction for XML
        entries = re.findall(r'<entry>(.*?)</entry>', data, re.DOTALL)
        
        for i, entry in enumerate(entries[:5]):
            title_match = re.search(r'<title>(.*?)</title>', entry, re.DOTALL)
            title = clean_html(title_match.group(1)) if title_match else "ArXiv Paper"
            
            summary_match = re.search(r'<summary>(.*?)</summary>', entry, re.DOTALL)
            summary = clean_html(summary_match.group(1)) if summary_match else ""
            
            link_match = re.search(r'<id>(.*?)</id>', entry)
            url = link_match.group(1) if link_match else ""
            
            published_match = re.search(r'<published>(.*?)</published>', entry)
            published = published_match.group(1)[:10] if published_match else datetime.now().strftime("%Y-%m-%d")
            
            results.append({
                "id": f"arxiv_{i}",
                "title": title[:200],
                "url": url,
                "snippet": truncate_snippet(summary),
                "timestamp": published,
                "source_type": "preprint",
                "provider": "ArXiv",
                "aggregator": "ArXiv API",
                "raw_confidence": 0.80,  # Preprint = moins fiable
                "metadata": {"preprint": True},
                "badges": ["⚠️ Préprint"]
            })
    except Exception as e:
        logger.error(f"ArXiv parser error: {e}")
    return results


def parse_europe_pmc(data: Dict, query: str) -> List[Dict]:
    """Parse Europe PMC results."""
    results = []
    try:
        result_list = data.get("resultList", {}).get("result", [])
        for i, item in enumerate(result_list[:10]):
            title = item.get("title", "Article")
            abstract = item.get("abstractText", "")
            year = item.get("pubYear")
            authors = item.get("authorString", "N/A")
            pmid = item.get("pmid", "")
            doi = item.get("doi", "")
            
            snippet = truncate_snippet(clean_html(abstract)) if abstract else f"Article européen ({year}). Auteurs: {authors}."
            
            url = f"https://europepmc.org/article/MED/{pmid}" if pmid else f"https://doi.org/{doi}" if doi else ""
            
            results.append({
                "id": f"europepmc_{i}",
                "title": title[:200],
                "url": url,
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "Europe PMC",
                "aggregator": "Europe PMC API",
                "raw_confidence": 0.88,
                "metadata": {"year": year, "authors": authors, "pmid": pmid}
            })
    except Exception as e:
        logger.error(f"Europe PMC parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# PARSERS OFFICIELS / SANTÉ
# ══════════════════════════════════════════════════════════════════════════════

def parse_fda(data: Dict, query: str) -> List[Dict]:
    """Parse FDA Drug Labels."""
    results = []
    try:
        items = data.get("results", [])
        for i, item in enumerate(items[:5]):
            openfda = item.get("openfda", {})
            brand_name = openfda.get("brand_name", ["Médicament"])[0]
            generic_name = openfda.get("generic_name", [""])[0]
            manufacturer = openfda.get("manufacturer_name", ["N/A"])[0]
            
            purpose = item.get("purpose", [""])[0] if item.get("purpose") else ""
            warnings = item.get("warnings", [""])[0][:200] if item.get("warnings") else ""
            
            snippet = f"Médicament: {brand_name} ({generic_name}). Fabricant: {manufacturer}. {purpose[:100]}"
            
            results.append({
                "id": f"fda_{i}",
                "title": f"{brand_name} - FDA Drug Label",
                "url": "https://www.fda.gov/drugs",
                "snippet": snippet,
                "timestamp": datetime.now().isoformat(),
                "source_type": "official",
                "provider": "FDA (USA)",
                "aggregator": "OpenFDA API",
                "raw_confidence": 0.95,
                "metadata": {"brand": brand_name, "generic": generic_name, "manufacturer": manufacturer}
            })
    except Exception as e:
        logger.error(f"FDA parser error: {e}")
    return results


def parse_clinicaltrials(data: Dict, query: str) -> List[Dict]:
    """Parse ClinicalTrials.gov results."""
    results = []
    try:
        studies = data.get("studies", [])
        for i, study in enumerate(studies[:10]):
            protocol = study.get("protocolSection", {})
            id_module = protocol.get("identificationModule", {})
            status_module = protocol.get("statusModule", {})
            desc_module = protocol.get("descriptionModule", {})
            
            nct_id = id_module.get("nctId", "")
            title = id_module.get("briefTitle", "Clinical Trial")
            status = status_module.get("overallStatus", "Unknown")
            brief_summary = desc_module.get("briefSummary", "")
            
            snippet = truncate_snippet(clean_html(brief_summary)) if brief_summary else f"Essai clinique ({status}). NCT: {nct_id}."
            
            results.append({
                "id": f"clinical_{nct_id}",
                "title": title[:200],
                "url": f"https://clinicaltrials.gov/study/{nct_id}",
                "snippet": snippet,
                "timestamp": datetime.now().isoformat(),
                "source_type": "official",
                "provider": "ClinicalTrials.gov",
                "aggregator": "ClinicalTrials API",
                "raw_confidence": 0.92,
                "metadata": {"nct_id": nct_id, "status": status}
            })
    except Exception as e:
        logger.error(f"ClinicalTrials parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# PARSERS LIVRES & ENCYCLOPÉDIES
# ══════════════════════════════════════════════════════════════════════════════

def parse_openlibrary(data: Dict, query: str) -> List[Dict]:
    """Parse OpenLibrary results."""
    results = []
    try:
        docs = data.get("docs", [])
        for i, doc in enumerate(docs[:10]):
            title = doc.get("title", "Livre")
            year = doc.get("first_publish_year")
            authors = doc.get("author_name", ["Inconnu"])
            author_str = ", ".join(authors[:2])
            subjects = doc.get("subject", [])[:3]
            key = doc.get("key", "")
            
            snippet = f"Livre publié en {year or 'N/A'}. Auteur(s): {author_str}. Sujets: {', '.join(subjects) if subjects else 'N/A'}."
            
            results.append({
                "id": f"openlibrary_{i}",
                "title": title[:200],
                "url": f"https://openlibrary.org{key}",
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "book",
                "provider": "OpenLibrary",
                "aggregator": "OpenLibrary API",
                "raw_confidence": 0.75,
                "metadata": {"year": year, "authors": author_str}
            })
    except Exception as e:
        logger.error(f"OpenLibrary parser error: {e}")
    return results


def parse_google_books(data: Dict, query: str) -> List[Dict]:
    """Parse Google Books results."""
    results = []
    try:
        items = data.get("items", [])
        for i, item in enumerate(items[:10]):
            volume_info = item.get("volumeInfo", {})
            title = volume_info.get("title", "Livre")
            authors = volume_info.get("authors", ["Inconnu"])
            author_str = ", ".join(authors[:2])
            published_date = volume_info.get("publishedDate", "")
            description = volume_info.get("description", "")
            link = volume_info.get("infoLink", "")
            
            snippet = truncate_snippet(clean_html(description)) if description else f"Livre de {author_str}. Publié: {published_date}."
            
            results.append({
                "id": f"gbooks_{i}",
                "title": title[:200],
                "url": link,
                "snippet": snippet,
                "timestamp": published_date[:10] if len(published_date) >= 10 else datetime.now().isoformat(),
                "source_type": "book",
                "provider": "Google Books",
                "aggregator": "Google Books API",
                "raw_confidence": 0.78,
                "metadata": {"authors": author_str, "published": published_date}
            })
    except Exception as e:
        logger.error(f"Google Books parser error: {e}")
    return results


def parse_wikipedia(data: Dict, query: str) -> List[Dict]:
    """Parse Wikipedia summary."""
    results = []
    try:
        if "title" in data and "extract" in data:
            title = data.get("title", query)
            extract = data.get("extract", "")
            url = data.get("content_urls", {}).get("desktop", {}).get("page", "")
            lang = "fr" if "fr.wikipedia" in url else "en"
            
            results.append({
                "id": f"wiki_{lang}_0",
                "title": title,
                "url": url or f"https://{lang}.wikipedia.org/wiki/{title.replace(' ', '_')}",
                "snippet": truncate_snippet(extract),
                "timestamp": datetime.now().isoformat(),
                "source_type": "encyclopedia",
                "provider": f"Wikipedia {lang.upper()}",
                "aggregator": "Wikipedia API",
                "raw_confidence": 0.82,
                "metadata": {"language": lang}
            })
    except Exception as e:
        logger.error(f"Wikipedia parser error: {e}")
    return results


def parse_duckduckgo(data: Dict, query: str) -> List[Dict]:
    """Parse DuckDuckGo Instant Answer."""
    results = []
    try:
        abstract = data.get("AbstractText", "")
        abstract_url = data.get("AbstractURL", "")
        abstract_source = data.get("AbstractSource", "")
        
        if abstract:
            results.append({
                "id": "ddg_abstract",
                "title": f"Résumé: {query}",
                "url": abstract_url,
                "snippet": truncate_snippet(abstract),
                "timestamp": datetime.now().isoformat(),
                "source_type": "encyclopedia",
                "provider": abstract_source or "DuckDuckGo",
                "aggregator": "DuckDuckGo API",
                "raw_confidence": 0.75,
                "metadata": {"source": abstract_source}
            })
        
        # Related topics
        for i, topic in enumerate(data.get("RelatedTopics", [])[:5]):
            if isinstance(topic, dict) and topic.get("Text"):
                results.append({
                    "id": f"ddg_topic_{i}",
                    "title": topic.get("Text", "")[:100],
                    "url": topic.get("FirstURL", ""),
                    "snippet": topic.get("Text", "")[:300],
                    "timestamp": datetime.now().isoformat(),
                    "source_type": "web",
                    "provider": "DuckDuckGo",
                    "aggregator": "DuckDuckGo API",
                    "raw_confidence": 0.65,
                    "metadata": {}
                })
    except Exception as e:
        logger.error(f"DuckDuckGo parser error: {e}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
# PARSERS ADDITIONNELS
# ══════════════════════════════════════════════════════════════════════════════

def parse_doaj(data: Dict, query: str) -> List[Dict]:
    """Parse DOAJ Open Access results."""
    results = []
    try:
        articles = data.get("results", [])
        for i, article in enumerate(articles[:10]):
            bibjson = article.get("bibjson", {})
            title = bibjson.get("title", "Article Open Access")
            abstract = bibjson.get("abstract", "")
            year = bibjson.get("year", "")
            authors = bibjson.get("author", [])
            author_str = ", ".join([a.get("name", "") for a in authors[:3]]) if authors else "N/A"
            
            links = bibjson.get("link", [])
            url = links[0].get("url", "") if links else ""
            
            snippet = truncate_snippet(clean_html(abstract)) if abstract else f"Article Open Access ({year}). Auteurs: {author_str}."
            
            results.append({
                "id": f"doaj_{i}",
                "title": title[:200],
                "url": url,
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "DOAJ",
                "aggregator": "DOAJ API",
                "raw_confidence": 0.85,
                "metadata": {"year": year, "authors": author_str, "open_access": True}
            })
    except Exception as e:
        logger.error(f"DOAJ parser error: {e}")
    return results


def parse_core(data: Dict, query: str) -> List[Dict]:
    """Parse CORE aggregator results."""
    results = []
    try:
        works = data.get("results", [])
        for i, work in enumerate(works[:10]):
            title = work.get("title", "Article")
            abstract = work.get("abstract", "")
            year = work.get("yearPublished")
            authors = work.get("authors", [])
            author_str = ", ".join([a.get("name", "") for a in authors[:3]]) if authors else "N/A"
            doi = work.get("doi", "")
            
            url = work.get("downloadUrl") or f"https://doi.org/{doi}" if doi else ""
            
            snippet = truncate_snippet(clean_html(abstract)) if abstract else f"Article académique ({year}). Auteurs: {author_str}."
            
            results.append({
                "id": f"core_{i}",
                "title": title[:200],
                "url": url,
                "snippet": snippet,
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "CORE",
                "aggregator": "CORE API",
                "raw_confidence": 0.82,
                "metadata": {"year": year, "authors": author_str, "doi": doi}
            })
    except Exception as e:
        logger.error(f"CORE parser error: {e}")
    return results


def parse_wikidata(data: Dict, query: str) -> List[Dict]:
    """Parse Wikidata entity search."""
    results = []
    try:
        entities = data.get("search", [])
        for i, entity in enumerate(entities[:5]):
            entity_id = entity.get("id", "")
            label = entity.get("label", query)
            description = entity.get("description", "")
            
            results.append({
                "id": f"wikidata_{entity_id}",
                "title": label,
                "url": f"https://www.wikidata.org/wiki/{entity_id}",
                "snippet": description or f"Entité Wikidata: {label}",
                "timestamp": datetime.now().isoformat(),
                "source_type": "encyclopedia",
                "provider": "Wikidata",
                "aggregator": "Wikidata API",
                "raw_confidence": 0.80,
                "metadata": {"entity_id": entity_id}
            })
    except Exception as e:
        logger.error(f"Wikidata parser error: {e}")
    return results


def parse_generic_health(data: Dict, query: str, provider_name: str = "Health API") -> List[Dict]:
    """Parser générique pour APIs de santé (WHO, CDC, NIH)."""
    results = []
    try:
        # Essayer différentes structures communes
        items = data.get("results", data.get("items", data.get("data", [])))
        if isinstance(items, list):
            for i, item in enumerate(items[:10]):
                title = item.get("title", item.get("name", "Article Santé"))
                description = item.get("description", item.get("content", item.get("summary", "")))
                url = item.get("url", item.get("link", ""))
                date = item.get("date", item.get("datePublished", ""))
                
                results.append({
                    "id": f"health_{i}",
                    "title": title[:200] if isinstance(title, str) else str(title)[:200],
                    "url": url,
                    "snippet": truncate_snippet(clean_html(description)) if description else f"Ressource santé: {title}",
                    "timestamp": date[:10] if date and len(str(date)) >= 10 else datetime.now().isoformat(),
                    "source_type": "official",
                    "provider": provider_name,
                    "aggregator": f"{provider_name} API",
                    "raw_confidence": 0.90,
                    "metadata": {}
                })
    except Exception as e:
        logger.error(f"Generic health parser error for {provider_name}: {e}")
    return results


def parse_who(data: Dict, query: str) -> List[Dict]:
    return parse_generic_health(data, query, "WHO (OMS)")

def parse_cdc(data: Dict, query: str) -> List[Dict]:
    return parse_generic_health(data, query, "CDC (USA)")

def parse_nih(data: Dict, query: str) -> List[Dict]:
    return parse_generic_health(data, query, "NIH")


def parse_springer(data: Dict, query: str) -> List[Dict]:
    """Parse Springer Nature API results."""
    results = []
    try:
        records = data.get("records", [])
        for i, record in enumerate(records[:10]):
            title = record.get("title", "Article Springer")
            abstract = record.get("abstract", "")
            doi = record.get("doi", "")
            year = record.get("publicationDate", "")[:4] if record.get("publicationDate") else ""
            creators = record.get("creators", [])
            author_str = ", ".join([c.get("creator", "") for c in creators[:3]]) if creators else "N/A"
            
            results.append({
                "id": f"springer_{i}",
                "title": title[:200],
                "url": f"https://doi.org/{doi}" if doi else record.get("url", ""),
                "snippet": truncate_snippet(clean_html(abstract)) if abstract else f"Article Springer ({year}). {author_str}.",
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "Springer Nature",
                "aggregator": "Springer API",
                "raw_confidence": 0.92,
                "metadata": {"year": year, "authors": author_str, "doi": doi},
                "badges": ["Éditeur"]
            })
    except Exception as e:
        logger.error(f"Springer parser error: {e}")
    return results


def parse_ieee(data: Dict, query: str) -> List[Dict]:
    """Parse IEEE Xplore API results."""
    results = []
    try:
        articles = data.get("articles", [])
        for i, article in enumerate(articles[:10]):
            title = article.get("title", "Article IEEE")
            abstract = article.get("abstract", "")
            doi = article.get("doi", "")
            year = article.get("publication_year", "")
            authors = article.get("authors", {}).get("authors", [])
            author_str = ", ".join([a.get("full_name", "") for a in authors[:3]]) if authors else "N/A"
            
            results.append({
                "id": f"ieee_{i}",
                "title": title[:200],
                "url": article.get("html_url", f"https://doi.org/{doi}" if doi else ""),
                "snippet": truncate_snippet(clean_html(abstract)) if abstract else f"Article IEEE ({year}). {author_str}.",
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "IEEE Xplore",
                "aggregator": "IEEE API",
                "raw_confidence": 0.93,
                "metadata": {"year": year, "authors": author_str, "doi": doi},
                "badges": ["Éditeur", "Conférence" if "conference" in article.get("content_type", "").lower() else ""]
            })
    except Exception as e:
        logger.error(f"IEEE parser error: {e}")
    return results


def parse_scopus(data: Dict, query: str) -> List[Dict]:
    """Parse Scopus/Elsevier API results."""
    results = []
    try:
        entries = data.get("search-results", {}).get("entry", [])
        for i, entry in enumerate(entries[:10]):
            title = entry.get("dc:title", "Article Scopus")
            doi = entry.get("prism:doi", "")
            year = entry.get("prism:coverDate", "")[:4] if entry.get("prism:coverDate") else ""
            author = entry.get("dc:creator", "N/A")
            publication = entry.get("prism:publicationName", "")
            
            results.append({
                "id": f"scopus_{i}",
                "title": title[:200],
                "url": f"https://doi.org/{doi}" if doi else entry.get("link", [{}])[0].get("@href", ""),
                "snippet": f"Article publié dans {publication} ({year}). Auteur: {author}.",
                "timestamp": f"{year}-01-01" if year else datetime.now().isoformat(),
                "source_type": "peer_reviewed",
                "provider": "Scopus (Elsevier)",
                "aggregator": "Scopus API",
                "raw_confidence": 0.94,
                "metadata": {"year": year, "authors": author, "doi": doi, "publication": publication},
                "badges": ["Éditeur"]
            })
    except Exception as e:
        logger.error(f"Scopus parser error: {e}")
    return results


def parse_nature(data: Dict, query: str) -> List[Dict]:
    """Parser générique pour Nature (scraping results)."""
    # Nature n'a pas d'API publique, utilisation limitée
    return []


# ══════════════════════════════════════════════════════════════════════════════
# DISPATCHER DE PARSERS
# ══════════════════════════════════════════════════════════════════════════════

PARSERS = {
    "pubmed": parse_pubmed,
    "semantic_scholar": parse_semantic_scholar,
    "crossref": parse_crossref,
    "arxiv": parse_arxiv,
    "europe_pmc": parse_europe_pmc,
    "fda": parse_fda,
    "clinicaltrials": parse_clinicaltrials,
    "openlibrary": parse_openlibrary,
    "google_books": parse_google_books,
    "wikipedia": parse_wikipedia,
    "duckduckgo": parse_duckduckgo,
    "doaj": parse_doaj,
    "core": parse_core,
    "wikidata": parse_wikidata,
    "who": parse_who,
    "cdc": parse_cdc,
    "nih": parse_nih,
    "springer": parse_springer,
    "ieee": parse_ieee,
    "scopus": parse_scopus,
    "nature": parse_nature,
    "default": lambda data, query: [],  # Fallback
}


def parse_api_response(api_name: str, data: Any, query: str) -> List[Dict]:
    """Dispatch vers le bon parser."""
    parser = PARSERS.get(api_name, PARSERS["default"])
    try:
        return parser(data, query)
    except Exception as e:
        logger.error(f"Parser dispatch error for {api_name}: {e}")
        return []
