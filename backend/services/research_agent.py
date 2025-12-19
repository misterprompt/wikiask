"""
🔬 RESEARCH AGENT v2.0 - Deep Research
=======================================
Agent de recherche approfondie multi-sources.
Combine orchestration API + extraction de contenu + synthèse.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from urllib.parse import quote

logger = logging.getLogger(__name__)


class ResearchAgent:
    """Agent de recherche approfondie pour le mode Expert."""
    
    def __init__(self):
        self._initialized = False
        logger.info("🔬 Research Agent v2.0 initialized")
    
    async def research(
        self, 
        query: str, 
        lang: str = "fr",
        max_time_seconds: int = 25
    ) -> Dict[str, Any]:
        """
        Effectue une recherche approfondie.
        
        Args:
            query: Question de recherche
            lang: Langue de réponse
            max_time_seconds: Temps maximum de recherche
            
        Returns:
            {success: bool, report: str, sources: [], domain: str, ...}
        """
        start = datetime.now()
        
        try:
            # 1. Orchestration multi-API
            from services.multi_api_orchestrator import orchestrate_search
            
            orchestration_result = await asyncio.wait_for(
                orchestrate_search(query, lang),
                timeout=max_time_seconds
            )
            
            sources = orchestration_result.get("sources", [])
            providers = orchestration_result.get("providers_consulted", [])
            
            # 2. Détecter le domaine
            domain = self._detect_domain(query)
            
            # 3. Générer le rapport structuré
            report = self._generate_report(query, sources, domain, lang)
            
            # 4. Extraire les liens
            links = self._extract_links(sources)
            
            elapsed = (datetime.now() - start).total_seconds()
            
            return {
                "success": True,
                "query": query,
                "domain": domain,
                "report": report,
                "sources": sources[:20],  # Top 20 sources
                "links": links[:15],      # Top 15 liens
                "providers_count": len(providers),
                "sources_count": len(sources),
                "pages_analyzed": len(sources),
                "sub_questions": self._generate_sub_questions(query),
                "elapsed_seconds": round(elapsed, 1)
            }
            
        except asyncio.TimeoutError:
            logger.warning(f"Research timeout after {max_time_seconds}s")
            return {
                "success": False,
                "error": "Research timeout",
                "query": query
            }
        except Exception as e:
            logger.error(f"Research error: {e}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    def _detect_domain(self, query: str) -> str:
        """Détecte le domaine de la requête."""
        q_lower = query.lower()
        
        domains = {
            "health": ["santé", "médical", "maladie", "symptôme", "traitement", "health", "medical", "disease"],
            "finance": ["bitcoin", "crypto", "bourse", "trading", "investir", "finance", "stock"],
            "tech": ["programming", "code", "python", "javascript", "api", "software", "développement"],
            "science": ["physique", "chimie", "biologie", "science", "quantum", "atome", "molécule"],
            "travel": ["voyage", "hôtel", "tourisme", "visiter", "travel", "destination"],
            "food": ["recette", "cuisine", "restaurant", "food", "recipe"],
            "sports": ["football", "sport", "match", "équipe", "joueur"],
            "entertainment": ["film", "série", "musique", "cinéma", "movie", "music"],
        }
        
        for domain, keywords in domains.items():
            if any(kw in q_lower for kw in keywords):
                return domain
        
        return "knowledge"
    
    def _generate_report(
        self, 
        query: str, 
        sources: List[Dict], 
        domain: str,
        lang: str
    ) -> str:
        """Génère un rapport structuré à partir des sources."""
        
        now = datetime.now().strftime("%d/%m/%Y à %H:%M")
        
        report = f"""# 📋 Rapport de Recherche

**Question:** {query}
**Date:** {now}
**Sources analysées:** {len(sources)}

---

## 🎯 Résumé Exécutif

"""
        
        # Ajouter les extraits des meilleures sources
        if sources:
            report += "Voici les informations clés identifiées dans les sources:\n\n"
            
            for i, source in enumerate(sources[:10], 1):
                title = source.get("title", "Source")[:80]
                snippet = source.get("snippet", "")[:300]
                provider = source.get("provider", "N/A")
                url = source.get("url", "")
                
                if snippet:
                    report += f"### [{i}] {title}\n"
                    report += f"*Source: {provider}*\n\n"
                    report += f"> {snippet}\n\n"
                    if url:
                        report += f"🔗 [Lien vers la source]({url})\n\n"
        else:
            report += "*Aucune source trouvée pour cette recherche.*\n\n"
        
        # Section domaine
        report += f"""
---

## 📊 Domaine Identifié

**Catégorie:** {domain.upper()}

## 📚 Méthodologie

Cette recherche a été effectuée en interrogeant simultanément plusieurs APIs et bases de données:
- Bases académiques (CrossRef, Semantic Scholar, CORE)
- Encyclopédies (Wikipedia, Wikidata)
- Sources spécialisées selon le domaine

---

## ⚠️ Avertissement

Ce rapport est généré automatiquement à partir de sources publiques. 
Les informations doivent être vérifiées avant toute utilisation critique.

*Généré par WikiAsk - wikiask.io*
"""
        
        return report
    
    def _extract_links(self, sources: List[Dict]) -> List[Dict]:
        """Extrait les liens des sources."""
        links = []
        seen_urls = set()
        
        for source in sources:
            url = source.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                links.append({
                    "title": source.get("title", "Lien")[:80],
                    "url": url,
                    "provider": source.get("provider", "N/A"),
                    "type": source.get("source_type", "web")
                })
        
        return links
    
    def _generate_sub_questions(self, query: str) -> List[str]:
        """Génère des sous-questions liées."""
        base = query.split(" ")[:3]
        base_phrase = " ".join(base)
        
        return [
            f"Qu'est-ce que {base_phrase}?",
            f"Comment fonctionne {base_phrase}?",
            f"Quelles sont les applications de {base_phrase}?",
        ]


# Singleton
research_agent = ResearchAgent()
