"""
🧪 TESTS - Deep Search v9
=========================
Tests unitaires, intégration, anti-hallucination, multilingue.
"""

import asyncio
import pytest
import json
from typing import Dict, List, Any


# ══════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def sample_sources():
    """Sources de test."""
    return [
        {
            "id": "test_1",
            "title": "Article scientifique sur le diabète",
            "snippet": "Le diabète de type 2 affecte 10% de la population mondiale selon l'OMS.",
            "url": "https://example.com/diabetes",
            "provider": "PubMed",
            "source_type": "peer_reviewed",
            "timestamp": "2024-01-15",
            "raw_confidence": 0.92,
            "metadata": {"authors": "Dr. Smith et al.", "year": 2024}
        },
        {
            "id": "test_2",
            "title": "Statistiques OMS",
            "snippet": "L'Organisation Mondiale de la Santé rapporte une augmentation de 30% des cas.",
            "url": "https://who.int/data",
            "provider": "WHO",
            "source_type": "official",
            "timestamp": "2024-06-01",
            "raw_confidence": 0.95,
            "metadata": {}
        },
        {
            "id": "test_3",
            "title": "Guide médical pratique",
            "snippet": "Le traitement repose sur l'alimentation et l'exercice physique.",
            "url": "https://example.com/guide",
            "provider": "DuckDuckGo",
            "source_type": "web",
            "timestamp": "2023-03-20",
            "raw_confidence": 0.65,
            "metadata": {}
        }
    ]


@pytest.fixture
def empty_sources():
    return []


@pytest.fixture
def contradictory_sources():
    """Sources avec contradictions."""
    return [
        {
            "id": "contra_1",
            "title": "Étude A",
            "snippet": "Le médicament X est efficace à 90%.",
            "provider": "Source A",
            "source_type": "peer_reviewed",
            "timestamp": "2024-01-01",
            "raw_confidence": 0.85,
            "url": "https://a.com"
        },
        {
            "id": "contra_2",
            "title": "Étude B",
            "snippet": "Le médicament X n'a montré aucune efficacité significative.",
            "provider": "Source B",
            "source_type": "peer_reviewed",
            "timestamp": "2024-02-01",
            "raw_confidence": 0.85,
            "url": "https://b.com"
        }
    ]


# ══════════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES - SCORING (v10)
# ══════════════════════════════════════════════════════════════════════════════

class TestConfidenceScoring:
    """Tests pour le calcul de confiance v10."""
    
    def test_empty_sources_returns_zero(self, empty_sources):
        """Score 0 si aucune source."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(empty_sources, "test")
        
        assert result["score"] == 0
        assert result["level"] == "faible"
        assert result["requires_human_review"] == True
    
    def test_peer_reviewed_boost_score(self, sample_sources):
        """Les sources peer_reviewed augmentent le score."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(sample_sources, "diabète")
        
        assert result["sub_scores"]["autorite"] > 0
        assert "peer_reviewed_count" in result["sub_scores"]
    
    def test_requires_human_review_on_low_score(self, sample_sources):
        """Badge requires_human_review si score < 50."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        # Sources de faible qualité
        low_quality = [
            {"id": "1", "title": "test", "snippet": "test", "provider": "blog", "source_type": "web", "timestamp": "2020-01-01", "raw_confidence": 0.3}
        ]
        
        result = calculate_confidence_v7(low_quality, "test")
        
        assert result["requires_human_review"] == True
    
    def test_sub_scores_present_v10(self, sample_sources):
        """Vérifie que tous les sous-scores v10 sont présents."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(sample_sources, "test")
        
        # Nouveaux noms de sous-scores v10
        required_sub_scores = [
            "pertinence",
            "autorite",
            "fraicheur",
            "diversite",
            "provider_diversity",
            "type_diversity",
            "total_sources"
        ]
        
        for key in required_sub_scores:
            assert key in result["sub_scores"], f"Missing sub_score: {key}"
    
    def test_justification_not_empty(self, sample_sources):
        """Vérifie que la justification textuelle est présente."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(sample_sources, "test")
        
        assert len(result["justification"]) > 0
    
    def test_justification_detailed_present(self, sample_sources):
        """Vérifie la justification détaillée avec emojis."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(sample_sources, "test")
        
        assert "justification_detailed" in result
        assert isinstance(result["justification_detailed"], list)
        assert len(result["justification_detailed"]) >= 4  # 4 sous-scores


# ══════════════════════════════════════════════════════════════════════════════
# TESTS CRITÈRES D'ACCEPTATION v10
# ══════════════════════════════════════════════════════════════════════════════

class TestAcceptanceCriteria:
    """Tests pour les critères d'acceptation stricts."""
    
    def test_human_review_when_few_providers(self):
        """Human review si moins de 3 providers."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        # Sources d'un seul provider
        sources = [
            {"id": "1", "title": "Test", "snippet": "test", "provider": "PubMed", "source_type": "peer_reviewed", "timestamp": "2024-01-01"},
            {"id": "2", "title": "Test2", "snippet": "test2", "provider": "PubMed", "source_type": "peer_reviewed", "timestamp": "2024-01-01"},
        ]
        
        result = calculate_confidence_v7(sources, "test")
        
        assert result["requires_human_review"] == True
        assert any("provider" in r.lower() for r in result["review_reasons"])
    
    def test_human_review_when_low_peer_review(self):
        """Human review si moins de 30% peer-review."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        # Majorité de sources web
        sources = [
            {"id": "1", "title": "Web1", "snippet": "test", "provider": "DuckDuckGo", "source_type": "web", "timestamp": "2024-01-01"},
            {"id": "2", "title": "Web2", "snippet": "test", "provider": "Google", "source_type": "web", "timestamp": "2024-01-01"},
            {"id": "3", "title": "Web3", "snippet": "test", "provider": "Bing", "source_type": "web", "timestamp": "2024-01-01"},
            {"id": "4", "title": "Web4", "snippet": "test", "provider": "Yahoo", "source_type": "web", "timestamp": "2024-01-01"},
            {"id": "5", "title": "Article", "snippet": "test", "provider": "PubMed", "source_type": "peer_reviewed", "timestamp": "2024-01-01"},
        ]
        
        result = calculate_confidence_v7(sources, "test")
        
        assert result["requires_human_review"] == True
    
    def test_providers_list_returned(self, sample_sources):
        """La liste des providers est retournée."""
        from services.multi_api_orchestrator import calculate_confidence_v7
        
        result = calculate_confidence_v7(sample_sources, "test")
        
        assert "providers_list" in result
        assert len(result["providers_list"]) > 0


# ══════════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES - CLUSTERING
# ══════════════════════════════════════════════════════════════════════════════

class TestClustering:
    """Tests pour le clustering thématique."""
    
    def test_cluster_by_source_type(self, sample_sources):
        """Vérifie le clustering par type de source."""
        from services.multi_api_orchestrator import cluster_by_theme
        
        clusters = cluster_by_theme(sample_sources, "diabète")
        
        assert len(clusters) > 0
        # Au moins un thème
        assert any(len(sources) > 0 for sources in clusters.values())
    
    def test_empty_themes_removed(self, sample_sources):
        """Les thèmes vides sont retirés."""
        from services.multi_api_orchestrator import cluster_by_theme
        
        clusters = cluster_by_theme(sample_sources, "test")
        
        for theme, sources in clusters.items():
            assert len(sources) > 0, f"Theme {theme} should not be empty"


# ══════════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES - DÉDUPLICATION
# ══════════════════════════════════════════════════════════════════════════════

class TestDeduplication:
    """Tests pour la déduplication sémantique."""
    
    def test_exact_url_duplicate(self):
        """Détecte les doublons par URL exacte."""
        from services.multi_api_orchestrator import is_duplicate
        
        source = {"title": "Test", "url": "https://example.com/page"}
        existing = [{"title": "Other", "url": "https://example.com/page"}]
        
        assert is_duplicate(source, existing) == True
    
    def test_similar_title_duplicate(self):
        """Détecte les doublons par similarité de titre."""
        from services.multi_api_orchestrator import is_duplicate
        
        source = {"title": "Article sur le diabète de type 2", "url": "https://a.com"}
        existing = [{"title": "Article sur le diabète de type 2", "url": "https://b.com"}]
        
        assert is_duplicate(source, existing) == True
    
    def test_different_content_not_duplicate(self):
        """Ne marque pas comme doublon du contenu différent."""
        from services.multi_api_orchestrator import is_duplicate
        
        source = {"title": "Le soleil", "url": "https://a.com"}
        existing = [{"title": "La lune", "url": "https://b.com"}]
        
        assert is_duplicate(source, existing) == False


# ══════════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES - PARSERS
# ══════════════════════════════════════════════════════════════════════════════

class TestParsers:
    """Tests pour les parsers d'API."""
    
    def test_pubmed_parser(self):
        """Test du parser PubMed."""
        from services.api_parsers import parse_pubmed
        
        data = {
            "esearchresult": {
                "idlist": ["12345", "67890"],
                "count": "2"
            }
        }
        
        results = parse_pubmed(data, "diabetes")
        
        assert len(results) == 2
        assert results[0]["provider"] == "PubMed (NIH)"
        assert results[0]["source_type"] == "peer_reviewed"
    
    def test_crossref_parser(self):
        """Test du parser CrossRef."""
        from services.api_parsers import parse_crossref
        
        data = {
            "message": {
                "items": [
                    {
                        "title": ["Test Article"],
                        "published": {"date-parts": [[2024, 1, 15]]},
                        "author": [{"family": "Smith"}],
                        "DOI": "10.1234/test",
                        "publisher": "Test Publisher"
                    }
                ]
            }
        }
        
        results = parse_crossref(data, "test")
        
        assert len(results) == 1
        assert results[0]["provider"] == "CrossRef"
        assert "DOI" in results[0]["snippet"]
    
    def test_parser_handles_empty(self):
        """Les parsers gèrent les données vides."""
        from services.api_parsers import parse_pubmed, parse_crossref
        
        assert parse_pubmed({}, "test") == []
        assert parse_crossref({}, "test") == []


# ══════════════════════════════════════════════════════════════════════════════
# TESTS ANTI-HALLUCINATION
# ══════════════════════════════════════════════════════════════════════════════

class TestAntiHallucination:
    """Tests pour vérifier que les affirmations sont sourcées."""
    
    def test_synthesis_prompt_requires_citations(self):
        """Le prompt exige des citations."""
        from endpoints.deep_search import build_synthesis_prompt
        
        sources = [{"title": "Test", "snippet": "Info test", "provider": "X", "source_type": "web"}]
        prompt = build_synthesis_prompt("test", sources)
        
        assert "[1]" in prompt or "citer" in prompt.lower()
        assert "non vérifiable" in prompt.lower()
    
    def test_faq_prompt_requires_sources(self):
        """Le prompt FAQ exige des sources."""
        from endpoints.deep_search import build_faq_prompt
        
        sources = [{"snippet": "Info test"}]
        prompt = build_faq_prompt("test", sources)
        
        assert "[Source" in prompt or "source" in prompt.lower()


# ══════════════════════════════════════════════════════════════════════════════
# TESTS MULTILINGUE
# ══════════════════════════════════════════════════════════════════════════════

class TestMultilingual:
    """Tests pour le support multilingue."""
    
    def test_detect_french(self):
        """Détecte le français."""
        from endpoints.deep_search import detect_language
        
        assert detect_language("Qu'est-ce que le diabète ?") == "fr"
        assert detect_language("Comment fonctionne le wifi ?") == "fr"
    
    def test_detect_english(self):
        """Détecte l'anglais."""
        from endpoints.deep_search import detect_language
        
        assert detect_language("What is diabetes?") == "en"
        assert detect_language("How does wifi work?") == "en"
    
    def test_detect_hebrew(self):
        """Détecte l'hébreu."""
        from endpoints.deep_search import detect_language
        
        assert detect_language("מה זה סוכרת?") == "he"
    
    def test_detect_arabic(self):
        """Détecte l'arabe."""
        from endpoints.deep_search import detect_language
        
        assert detect_language("ما هو مرض السكري؟") == "ar"
    
    def test_default_to_french(self):
        """Défaut vers français si ambigu."""
        from endpoints.deep_search import detect_language
        
        assert detect_language("xyz 123") == "fr"


# ══════════════════════════════════════════════════════════════════════════════
# TESTS DÉTECTION DE DOMAINE
# ══════════════════════════════════════════════════════════════════════════════

class TestDomainDetection:
    """Tests pour la détection de domaine."""
    
    def test_detect_health_domain(self):
        """Détecte le domaine santé."""
        from endpoints.deep_search import detect_domain
        
        assert detect_domain("diabète traitement symptômes") == "health"
        assert detect_domain("VIH SIDA treatment") == "health"
        assert detect_domain("cancer diagnosis therapy") == "health"
    
    def test_detect_ai_ml_domain(self):
        """Détecte le domaine IA/ML."""
        from endpoints.deep_search import detect_domain
        
        assert detect_domain("machine learning deep neural network") == "ai_ml"
        assert detect_domain("gym openai reinforcement learning") == "ai_ml"
        assert detect_domain("transformer GPT LLM model") == "ai_ml"
    
    def test_detect_general_domain(self):
        """Détecte le domaine général."""
        from endpoints.deep_search import detect_domain
        
        assert detect_domain("histoire de France") == "general"
        assert detect_domain("recette de cuisine") == "general"
    
    def test_ambiguous_gym_query(self):
        """Test du cas ambigu 'gym' (IA et santé)."""
        from endpoints.deep_search import detect_domain
        
        # 'gym' seul est ambigu - devrait détecter health (fitness) ou ai_ml (OpenAI Gym)
        result = detect_domain("gym")
        assert result in ["health", "ai_ml", "general"]


# ══════════════════════════════════════════════════════════════════════════════
# TESTS D'INTÉGRATION
# ══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """Tests d'intégration end-to-end."""
    
    @pytest.mark.asyncio
    async def test_orchestrator_returns_structure(self):
        """L'orchestrateur retourne la bonne structure."""
        from services.multi_api_orchestrator import orchestrate_search
        
        result = await orchestrate_search("test query", "fr", None)
        
        assert "sources" in result
        assert "providers_consulted" in result
        assert "stats" in result
        assert isinstance(result["sources"], list)
    
    @pytest.mark.asyncio
    async def test_academic_table_generated(self):
        """Le tableau académique est généré."""
        from endpoints.deep_search import generate_academic_table
        
        sources = [
            {"title": "Test", "provider": "X", "source_type": "peer_reviewed", 
             "url": "https://test.com", "timestamp": "2024-01-01", "metadata": {"authors": "A"}}
        ]
        
        table = generate_academic_table(sources)
        
        assert "| #" in table
        assert "Auteur" in table
        assert "Année" in table


# ══════════════════════════════════════════════════════════════════════════════
# TESTS DE LOGS / AUDIT
# ══════════════════════════════════════════════════════════════════════════════

class TestLogging:
    """Tests pour les logs d'audit."""
    
    def test_log_format_contains_required_fields(self):
        """Vérifie que le format de log contient les champs requis."""
        # Ce test vérifie la structure du log, pas son exécution
        required_fields = [
            "request_id",
            "user_lang",
            "providers_consulted",
            "sources_count",
            "confidence_score",
            "requires_human_review"
        ]
        
        # Les champs sont bien utilisés dans deep_search.py
        import inspect
        from endpoints import deep_search
        
        source_code = inspect.getsource(deep_search)
        
        for field in required_fields:
            assert field in source_code, f"Log field {field} not found in deep_search.py"


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
