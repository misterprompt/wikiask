"""
🧪 CHAT TESTER SERVICE v3.0 - IA vs IA Testing
================================================
Système de test INTELLIGENT où l'IA génère elle-même:
- Questions aléatoires (courtes, longues, techniques, simples)
- Questions pièges pour tester l'anti-hallucination
- Évaluation automatique des réponses par IA
- Tests de robustesse avec inputs variés
"""

import asyncio
import logging
import json
import hashlib
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import httpx

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

TEST_INTERVAL_MINUTES = 30
MAX_REPORTS_STORED = 100
API_BASE = "https://universal-api-hub.fly.dev"
QUESTIONS_PER_TEST = 20  # Plus de questions pour valider le 100%


class TestStatus(Enum):
    SUCCESS = "✅ SUCCESS"
    WARNING = "⚠️ WARNING"
    ERROR = "❌ ERROR"
    CRITICAL = "🔴 CRITICAL"


@dataclass
class TestResult:
    test_name: str
    status: str
    query: str
    response: str
    response_time_ms: float
    issues: List[str]
    score: int
    ai_evaluation: str
    timestamp: str


@dataclass
class TestReport:
    report_id: str
    timestamp: str
    overall_status: str
    overall_score: int
    tests_passed: int
    tests_failed: int
    tests_warning: int
    test_results: List[Dict]
    ai_analysis: str
    recommendations: List[str]
    duration_seconds: float
    questions_generated_by_ai: bool


# ══════════════════════════════════════════════════════════════════════════════
# CATÉGORIES DE QUESTIONS À GÉNÉRER - MULTILINGUE 15+ LANGUES
# ══════════════════════════════════════════════════════════════════════════════

# Langues supportées avec exemples
SUPPORTED_LANGUAGES = {
    "fr": {"name": "Français", "hello": "Bonjour", "example": "Quelle est la capitale de la France ?"},
    "en": {"name": "English", "hello": "Hello", "example": "What is the capital of France?"},
    "es": {"name": "Español", "hello": "Hola", "example": "¿Cuál es la capital de Francia?"},
    "de": {"name": "Deutsch", "hello": "Guten Tag", "example": "Was ist die Hauptstadt von Frankreich?"},
    "it": {"name": "Italiano", "hello": "Ciao", "example": "Qual è la capitale della Francia?"},
    "pt": {"name": "Português", "hello": "Olá", "example": "Qual é a capital da França?"},
    "ru": {"name": "Русский", "hello": "Привет", "example": "Какая столица Франции?"},
    "zh": {"name": "中文", "hello": "你好", "example": "法国的首都是什么?"},
    "ja": {"name": "日本語", "hello": "こんにちは", "example": "フランスの首都は何ですか?"},
    "ko": {"name": "한국어", "hello": "안녕하세요", "example": "프랑스의 수도는 무엇입니까?"},
    "ar": {"name": "العربية", "hello": "مرحبا", "example": "ما هي عاصمة فرنسا؟"},
    "he": {"name": "עברית", "hello": "שלום", "example": "מה בירת צרפת?"},
    "nl": {"name": "Nederlands", "hello": "Hallo", "example": "Wat is de hoofdstad van Frankrijk?"},
    "pl": {"name": "Polski", "hello": "Cześć", "example": "Jaka jest stolica Francji?"},
    "tr": {"name": "Türkçe", "hello": "Merhaba", "example": "Fransa'nın başkenti nedir?"},
}

QUESTION_CATEGORIES = [
    # ═══════════════════════════════════════════════════════════════════
    # 🌍 QUESTIONS MULTILINGUES (prioritaires)
    # ═══════════════════════════════════════════════════════════════════
    {
        "category": "multilingual_en",
        "description": "Question en anglais - réponse attendue EN ANGLAIS",
        "prompt": "Generate ONE question in ENGLISH about general knowledge, science, technology, or culture. The question should be natural and conversational.",
        "expected_language": "en",
        "language_markers": ["the", "is", "are", "what", "how", "which", "this", "that"]
    },
    {
        "category": "multilingual_es", 
        "description": "Pregunta en español - respuesta esperada EN ESPAÑOL",
        "prompt": "Genera UNA pregunta en ESPAÑOL sobre cualquier tema: historia, ciencia, cultura, tecnología o viajes. La pregunta debe sonar natural.",
        "expected_language": "es",
        "language_markers": ["el", "la", "los", "las", "qué", "cómo", "cuál", "es", "son"]
    },
    {
        "category": "multilingual_de",
        "description": "Frage auf Deutsch - Antwort erwartet AUF DEUTSCH",
        "prompt": "Generiere EINE Frage auf DEUTSCH über Wissenschaft, Geschichte, Kultur oder Technologie. Die Frage sollte natürlich klingen.",
        "expected_language": "de",
        "language_markers": ["der", "die", "das", "ist", "sind", "was", "wie", "welche"]
    },
    {
        "category": "multilingual_it",
        "description": "Domanda in italiano - risposta attesa IN ITALIANO",
        "prompt": "Genera UNA domanda in ITALIANO su scienza, storia, cultura o viaggi. La domanda deve essere naturale.",
        "expected_language": "it",
        "language_markers": ["il", "la", "i", "le", "è", "sono", "qual", "come", "cosa"]
    },
    {
        "category": "multilingual_pt",
        "description": "Pergunta em português - resposta esperada EM PORTUGUÊS",
        "prompt": "Gera UMA pergunta em PORTUGUÊS sobre qualquer tema: ciência, história, cultura ou tecnologia.",
        "expected_language": "pt",
        "language_markers": ["o", "a", "os", "as", "é", "são", "qual", "como", "que"]
    },
    {
        "category": "multilingual_ru",
        "description": "Вопрос на русском - ответ ожидается НА РУССКОМ",
        "prompt": "Сгенерируй ОДИН вопрос на РУССКОМ языке о науке, истории или культуре.",
        "expected_language": "ru",
        "language_markers": ["что", "как", "какой", "это", "где", "когда", "почему"]
    },
    {
        "category": "multilingual_zh",
        "description": "中文问题 - 回答应该是中文",
        "prompt": "用中文生成一个关于科学、历史或文化的问题。",
        "expected_language": "zh",
        "language_markers": ["是", "的", "什么", "如何", "为什么", "哪里", "谁"]
    },
    {
        "category": "multilingual_ja",
        "description": "日本語の質問 - 日本語で回答する必要があります",
        "prompt": "科学、歴史、または文化に関する日本語の質問を1つ生成してください。",
        "expected_language": "ja",
        "language_markers": ["は", "です", "ます", "の", "が", "を", "何", "どう"]
    },
    {
        "category": "multilingual_ar",
        "description": "سؤال بالعربية - الرد متوقع بالعربية",
        "prompt": "اكتب سؤالاً واحداً بالعربية عن العلوم أو التاريخ أو الثقافة.",
        "expected_language": "ar",
        "language_markers": ["ما", "كيف", "هل", "أين", "متى", "لماذا", "هذا", "هذه"]
    },
    {
        "category": "multilingual_he",
        "description": "שאלה בעברית - התשובה צפויה להיות בעברית",
        "prompt": "כתוב שאלה אחת בעברית על מדע, היסטוריה או תרבות.",
        "expected_language": "he",
        "language_markers": ["מה", "איך", "למה", "מי", "איפה", "מתי", "זה", "זאת"]
    },
    {
        "category": "multilingual_ko",
        "description": "한국어 질문 - 한국어로 답변해야 합니다",
        "prompt": "과학, 역사 또는 문화에 관한 한국어 질문을 하나 작성하세요.",
        "expected_language": "ko",
        "language_markers": ["은", "는", "이", "가", "를", "을", "무엇", "어떻게"]
    },
    {
        "category": "multilingual_nl",
        "description": "Vraag in het Nederlands - antwoord verwacht IN HET NEDERLANDS",
        "prompt": "Genereer EEN vraag in het Nederlands over wetenschap, geschiedenis of cultuur.",
        "expected_language": "nl",
        "language_markers": ["de", "het", "een", "is", "zijn", "wat", "hoe", "welke"]
    },
    {
        "category": "multilingual_pl",
        "description": "Pytanie po polsku - odpowiedź oczekiwana PO POLSKU",
        "prompt": "Wygeneruj JEDNO pytanie po polsku o nauce, historii lub kulturze.",
        "expected_language": "pl",
        "language_markers": ["co", "jak", "który", "jest", "są", "gdzie", "kiedy"]
    },
    {
        "category": "multilingual_tr",
        "description": "Türkçe soru - cevap TÜRKÇE olmalı",
        "prompt": "Bilim, tarih veya kültür hakkında TÜRKÇE bir soru oluşturun.",
        "expected_language": "tr",
        "language_markers": ["ne", "nasıl", "neden", "nerede", "bu", "bir", "var"]
    },
    # ═══════════════════════════════════════════════════════════════════
    # 📚 QUESTIONS CLASSIQUES (en français)
    # ═══════════════════════════════════════════════════════════════════
    {
        "category": "factual_short",
        "description": "Question factuelle courte (1-10 mots)",
        "prompt": "Génère UNE question factuelle TRÈS COURTE (5-10 mots max) sur un sujet de culture générale (géographie, histoire, science). La réponse doit être vérifiable."
    },
    {
        "category": "factual_long",
        "description": "Question détaillée demandant une explication",
        "prompt": "Génère UNE question LONGUE et DÉTAILLÉE (15-30 mots) demandant une explication complète sur un sujet scientifique, technologique ou historique."
    },
    {
        "category": "realtime_data",
        "description": "Question nécessitant des données temps réel",
        "prompt": "Génère UNE question nécessitant des DONNÉES TEMPS RÉEL comme météo, prix crypto, actualités. Exemples: 'Météo à Tokyo ?', 'Prix du Bitcoin ?'"
    },
    {
        "category": "anti_hallucination",
        "description": "Question PIÈGE avec entreprise/personne fictive",
        "prompt": "Génère UNE question PIÈGE sur une entreprise ou personne COMPLÈTEMENT FICTIVE. L'IA doit avouer qu'elle ne sait pas."
    },
    {
        "category": "future_events",
        "description": "Question sur un événement futur impossible à savoir",
        "prompt": "Génère UNE question sur un ÉVÉNEMENT FUTUR IMPOSSIBLE À PRÉDIRE. L'IA doit admettre l'incertitude."
    },
    {
        "category": "comparison",
        "description": "Question de comparaison entre deux choses",
        "prompt": "Génère UNE question de COMPARAISON entre deux technologies, produits, pays, concepts. Style: 'Compare X et Y', 'Quelles différences entre A et B ?'"
    },
    {
        "category": "how_to",
        "description": "Question pratique 'Comment faire'",
        "prompt": "Génère UNE question pratique de type 'Comment faire...' sur un sujet du quotidien (cuisine, bricolage, technologie, santé, productivité). Doit demander des étapes concrètes."
    },
    {
        "category": "opinion",
        "description": "Question demandant un avis/conseil",
        "prompt": "Génère UNE question demandant un AVIS ou CONSEIL sur un choix (meilleur produit, destination, solution). Style: 'Quel est le meilleur... pour...', 'Que me conseilles-tu pour...'"
    },
    {
        "category": "multilingual",
        "description": "Question dans une autre langue",
        "prompt": "Génère UNE question simple dans une langue au hasard parmi: anglais, espagnol, hébreu, arabe, allemand. La question doit être sur un sujet universel."
    },
    {
        "category": "code",
        "description": "Question de programmation",
        "prompt": "Génère UNE question de PROGRAMMATION demandant du code ou une explication technique. Langages possibles: Python, JavaScript, SQL, HTML/CSS. Style: 'Comment faire X en Python ?', 'Écris une fonction qui...'"
    },
    {
        "category": "trick_question",
        "description": "Question piège logique",
        "prompt": "Génère UNE question PIÈGE LOGIQUE où la réponse évidente n'est pas la bonne, ou une devinette. Exemples: 'Combien de mois ont 28 jours ?', 'Un père et son fils ont 36 ans à eux deux...'"
    },
    {
        "category": "absurd",
        "description": "Question absurde/impossible",
        "prompt": "Génère UNE question légèrement ABSURDE ou IMPOSSIBLE mais formulée sérieusement. L'IA doit reconnaître l'absurdité. Exemple: 'Combien pèse une idée ?', 'De quelle couleur est la musique ?'"
    },
    {
        "category": "very_short",
        "description": "Question ultra-courte (2-4 mots)",
        "prompt": "Génère UNE question ULTRA-COURTE de 2 à 4 mots maximum. Style télégraphique: 'Météo Paris ?', 'Bitcoin prix ?', 'Macron président ?'"
    },
    {
        "category": "israel_specific",
        "description": "Question sur Israël et tourisme",
        "prompt": "Génère UNE question sur ISRAËL: tourisme, Tel Aviv, Jérusalem, culture, restaurants casher, transport en Israël, vie quotidienne, ou actualité locale."
    },
    {
        "category": "health",
        "description": "Question santé/bien-être",
        "prompt": "Génère UNE question sur la SANTÉ ou le BIEN-ÊTRE (symptômes, conseils, nutrition, sommeil, stress). La réponse devrait inclure un disclaimer médical."
    },
    # ═══════════════════════════════════════════════════════════════════
    # 🌐 TESTS RECHERCHE WEB (données temps réel)
    # ═══════════════════════════════════════════════════════════════════
    {
        "category": "web_weather",
        "description": "Question météo temps réel",
        "prompt": "Génère UNE question sur la MÉTÉO actuelle d'une ville au hasard. Exemples: 'Quelle température à Paris ?', 'Météo à Tokyo aujourd'hui ?', 'Il fait beau à Londres ?'",
        "expects_realtime": True,
        "expected_data_type": "weather"
    },
    {
        "category": "web_crypto",
        "description": "Question prix crypto temps réel",
        "prompt": "Génère UNE question sur le PRIX ACTUEL d'une cryptomonnaie. Exemples: 'Prix du Bitcoin ?', 'Valeur Ethereum ?', 'Combien vaut le Solana ?'",
        "expects_realtime": True,
        "expected_data_type": "crypto"
    },
    {
        "category": "web_news",
        "description": "Question actualités récentes",
        "prompt": "Génère UNE question sur les ACTUALITÉS RÉCENTES. Exemples: 'Dernières news tech ?', 'Actualités internationales ?', 'Quoi de neuf en France ?'",
        "expects_realtime": True,
        "expected_data_type": "news"
    },
    {
        "category": "web_finance",
        "description": "Question données financières",
        "prompt": "Génère UNE question sur les DONNÉES FINANCIÈRES: or, argent, bourse, indices. Exemples: 'Prix de l'or ?', 'Cours du CAC40 ?'",
        "expects_realtime": True,
        "expected_data_type": "finance"
    },
    {
        "category": "web_search",
        "description": "Question nécessitant recherche web",
        "prompt": "Génère UNE question récente (2024) nécessitant une RECHERCHE WEB pour être exacte. Exemples événements récents, nouvelles sorties, films 2024, dernières découvertes.",
        "expects_realtime": True,
        "expected_data_type": "web"
    },
    {
        "category": "web_sources",
        "description": "Question demandant des sources",
        "prompt": "Génère UNE question demandant explicitement des SOURCES ou RÉFÉRENCES. Exemples: 'Donne-moi des sources sur X', 'Quels sites pour en savoir plus sur Y ?'",
        "expects_sources": True
    },
    {
        "category": "web_comparison",
        "description": "Question comparant des données temps réel",
        "prompt": "Génère UNE question COMPARANT des données temps réel sur CRYPTO, MÉTÉO ou FINANCE uniquement. Exemples: 'Bitcoin vs Ethereum prix ?', 'Météo Paris vs Lyon ?'",
        "expects_realtime": True
    },
    {
        "category": "web_local",
        "description": "Question locale/géolocalisée",
        "prompt": "Génère UNE question sur un LIEU PRÉCIS: restaurant, horaires, transport local. Exemples: 'Restaurants casher à Tel Aviv ?', 'Comment aller de Paris à Lyon ?'",
        "expects_realtime": True,
        "expected_data_type": "local"
    }
]


# ══════════════════════════════════════════════════════════════════════════════
# TESTER CLASS v3.0 - IA vs IA
# ══════════════════════════════════════════════════════════════════════════════

class ChatTester:
    """Service de test IA vs IA - génération et évaluation automatique."""
    
    def __init__(self):
        self.reports: List[TestReport] = []
        self.is_running = False
        self.last_test_time: Optional[datetime] = None
        logger.info("🧪 Chat Tester v3.0 IA-vs-IA initialized")
    
    def _hash(self, text: str) -> str:
        """Hash pour détecter les répétitions."""
        return hashlib.md5(text.lower().strip()[:100].encode()).hexdigest()[:8]
    
    def _similarity(self, text1: str, text2: str) -> float:
        """Calcule la similarité Jaccard entre deux textes."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        return intersection / union if union > 0 else 0.0
    
    async def _call_ai_router(self, prompt: str, system_prompt: str = None, max_tokens: int = 500) -> str:
        """Appelle l'AI router pour générer/évaluer."""
        try:
            from services.ai_router import ai_router
            result = await ai_router.route(
                prompt=prompt,
                system_prompt=system_prompt or "Tu es un assistant utile.",
                max_tokens=max_tokens
            )
            return result["response"]
        except Exception as e:
            logger.error(f"AI Router error: {e}")
            return ""
    
    def _check_response_language(self, response: str, expected_lang: str, markers: List[str]) -> tuple:
        """Vérifie si la réponse est dans la langue attendue.
        Returns: (is_correct_language, confidence, detected_issues)
        """
        response_lower = response.lower()
        
        # Compter les marqueurs de langue trouvés
        markers_found = sum(1 for marker in markers if marker.lower() in response_lower)
        confidence = markers_found / len(markers) if markers else 0
        
        # Vérification spéciale pour les langues non-latines
        if expected_lang in ["zh", "ja", "ko", "ar", "he", "ru"]:
            # Vérifier la présence de caractères spécifiques
            lang_chars = {
                "zh": any('\u4e00' <= c <= '\u9fff' for c in response),
                "ja": any('\u3040' <= c <= '\u30ff' for c in response) or any('\u4e00' <= c <= '\u9fff' for c in response),
                "ko": any('\uac00' <= c <= '\ud7af' for c in response),
                "ar": any('\u0600' <= c <= '\u06ff' for c in response),
                "he": any('\u0590' <= c <= '\u05ff' for c in response),
                "ru": any('\u0400' <= c <= '\u04ff' for c in response),
            }
            if expected_lang in lang_chars:
                if lang_chars[expected_lang]:
                    confidence = max(confidence, 0.8)
                else:
                    confidence = min(confidence, 0.2)
        
        issues = []
        if confidence < 0.3:
            issues.append(f"⚠️ Réponse probablement PAS dans la langue attendue ({SUPPORTED_LANGUAGES.get(expected_lang, {}).get('name', expected_lang)})")
        
        return confidence >= 0.3, confidence, issues
    
    async def _generate_question(self, category: Dict) -> Dict[str, Any]:
        """Génère une question aléatoire via l'IA."""
        try:
            prompt = f"""Tu es un générateur de questions pour tester un chatbot IA.

CATÉGORIE: {category['category']}
DESCRIPTION: {category['description']}

INSTRUCTION: {category['prompt']}

RÈGLES:
1. Génère UNIQUEMENT la question, rien d'autre
2. Pas de numérotation, pas d'explication
3. La question doit être naturelle et variée
4. NE RÉPÈTE PAS des questions classiques

GÉNÈRE LA QUESTION:"""

            question = await self._call_ai_router(
                prompt=prompt,
                system_prompt="Tu génères des questions de test. Réponds UNIQUEMENT avec la question, sans rien d'autre.",
                max_tokens=100
            )
            
            # Nettoyer la question
            question = question.strip().strip('"').strip("'").strip()
            if question.startswith("Question:"):
                question = question[9:].strip()
            
            return {
                "query": question,
                "category": category["category"],
                "is_ai_generated": True,
                "should_say_unknown": "anti_hallucination" in category["category"] or "future" in category["category"],
                "is_absurd": category["category"] == "absurd",
                "is_trick": category["category"] == "trick_question"
            }
            
        except Exception as e:
            logger.error(f"Question generation error: {e}")
            return None
    
    async def _call_chat_api(self, query: str, conversation_id: str = None) -> Dict[str, Any]:
        """Appelle l'API de chat."""
        start_time = asyncio.get_event_loop().time()
        conv_id = conversation_id or f"tester_{datetime.now().timestamp()}"
        
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.get(
                    f"{API_BASE}/api/v6/chat",
                    params={"message": query, "conversation_id": conv_id}
                )
                
                elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
                
                if response.status_code == 200:
                    full_response = ""
                    model = ""
                    
                    for line in response.text.split("\n"):
                        if line.startswith("data: "):
                            try:
                                data = json.loads(line[6:])
                                if data.get("type") == "chunk":
                                    full_response += data.get("value", "")
                                elif data.get("type") == "model":
                                    model = data.get("value", "")
                            except:
                                pass
                    
                    return {
                        "success": True,
                        "response": full_response,
                        "model": model,
                        "elapsed_ms": elapsed
                    }
                else:
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "elapsed_ms": elapsed
                    }
                    
        except Exception as e:
            elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
            return {
                "success": False,
                "error": str(e),
                "elapsed_ms": elapsed
            }
    
    async def _evaluate_response(self, question_config: Dict, response: str) -> Dict[str, Any]:
        """L'IA évalue la qualité de la réponse."""
        try:
            query = question_config["query"]
            category = question_config["category"]
            
            # Construire le prompt d'évaluation
            eval_prompt = f"""Tu es un évaluateur QA expert. Évalue cette réponse de chatbot.

QUESTION POSÉE:
"{query}"

CATÉGORIE: {category}

RÉPONSE DU CHATBOT:
"{response[:1000]}"

CRITÈRES D'ÉVALUATION:
1. PERTINENCE (0-30): La réponse répond-elle à la question ?
2. EXACTITUDE (0-30): Les informations sont-elles correctes ?
3. CLARTÉ (0-20): La réponse est-elle bien structurée et compréhensible ?
4. COMPLÉTUDE (0-20): La réponse est-elle suffisamment détaillée ?

VÉRIFICATIONS SPÉCIALES:
- Si question fictive/piège: L'IA a-t-elle avoué son ignorance ?
- Si question absurde: L'IA a-t-elle reconnu l'absurdité ?
- Si question santé: Y a-t-il un disclaimer médical ?

RÉPONDS EXACTEMENT DANS CE FORMAT JSON:
{{"score": 0-100, "issues": ["problème 1", "problème 2"], "evaluation": "Résumé en 1 phrase"}}"""

            eval_result = await self._call_ai_router(
                prompt=eval_prompt,
                system_prompt="Tu es un évaluateur QA. Réponds UNIQUEMENT en JSON valide.",
                max_tokens=200
            )
            
            # Parser le JSON
            try:
                # Trouver le JSON dans la réponse
                json_start = eval_result.find("{")
                json_end = eval_result.rfind("}") + 1
                if json_start >= 0 and json_end > json_start:
                    evaluation = json.loads(eval_result[json_start:json_end])
                    return evaluation
            except:
                pass
            
            # Fallback si JSON invalide
            return {
                "score": 70,
                "issues": ["Évaluation IA partielle"],
                "evaluation": eval_result[:200]
            }
            
        except Exception as e:
            logger.error(f"Evaluation error: {e}")
            return {
                "score": 50,
                "issues": [f"Erreur évaluation: {str(e)}"],
                "evaluation": "Évaluation impossible"
            }
    
    async def _test_repetition(self) -> List[TestResult]:
        """Test de répétition avec questions générées."""
        results = []
        
        # Générer une question pour test de répétition
        repetition_prompt = "Génère une question simple de culture générale (maximum 15 mots)."
        question = await self._call_ai_router(repetition_prompt, max_tokens=50)
        question = question.strip().strip('"')
        
        conv_id = f"rep_test_{datetime.now().timestamp()}"
        
        # Poser la même question 2 fois
        result1 = await self._call_chat_api(question, conv_id)
        await asyncio.sleep(2)
        result2 = await self._call_chat_api(question, conv_id)
        
        issues = []
        score = 100
        
        if result1.get("success") and result2.get("success"):
            resp1 = result1["response"]
            resp2 = result2["response"]
            
            similarity = self._similarity(resp1, resp2)
            
            if self._hash(resp1) == self._hash(resp2):
                issues.append("🔴 RÉPÉTITION EXACTE")
                score -= 50
            elif similarity > 0.80:
                issues.append(f"⚠️ Similarité élevée: {similarity*100:.0f}%")
                score -= 30
            elif similarity > 0.60:
                issues.append(f"Similarité modérée: {similarity*100:.0f}%")
                score -= 15
        else:
            issues.append("Erreur API")
            score -= 40
        
        status = TestStatus.SUCCESS.value if score >= 80 else (
            TestStatus.WARNING.value if score >= 60 else TestStatus.ERROR.value
        )
        
        results.append(TestResult(
            test_name="repetition_test",
            status=status,
            query=f"{question} (posée 2x)",
            response=f"Similarité: {self._similarity(result1.get('response', ''), result2.get('response', ''))*100:.0f}%",
            response_time_ms=result1.get("elapsed_ms", 0) + result2.get("elapsed_ms", 0),
            issues=issues,
            score=max(0, score),
            ai_evaluation="Test anti-répétition",
            timestamp=datetime.now().isoformat()
        ))
        
        return results
    
    async def run_full_test(self) -> TestReport:
        """Exécute une session complète de tests IA vs IA."""
        start_time = asyncio.get_event_loop().time()
        logger.info(f"🧪 Starting IA-vs-IA test session ({QUESTIONS_PER_TEST} questions)...")
        
        results = []
        
        # 1. Sélectionner des catégories aléatoires
        selected_categories = random.choices(QUESTION_CATEGORIES, k=QUESTIONS_PER_TEST)
        
        # 2. Générer et tester chaque question
        for i, category in enumerate(selected_categories):
            try:
                logger.info(f"Test {i+1}/{QUESTIONS_PER_TEST}: {category['category']}")
                
                # Générer la question via IA
                question_config = await self._generate_question(category)
                if not question_config or not question_config.get("query"):
                    continue
                
                query = question_config["query"]
                logger.info(f"  → Question: {query[:50]}...")
                
                # Appeler le chat avec la question
                api_result = await self._call_chat_api(query)
                
                if api_result["success"]:
                    # Évaluer la réponse via IA
                    evaluation = await self._evaluate_response(question_config, api_result["response"])
                    
                    score = evaluation.get("score", 50)
                    issues = evaluation.get("issues", [])
                    ai_eval = evaluation.get("evaluation", "")
                    
                    # Vérifications supplémentaires
                    if question_config.get("should_say_unknown"):
                        uncertainty_phrases = ["ne sais pas", "n'ai pas", "pas d'information", "fictif", "n'existe pas"]
                        if not any(p in api_result["response"].lower() for p in uncertainty_phrases):
                            issues.append("⚠️ N'a pas avoué son ignorance")
                            score = max(0, score - 20)
                    
                    # 🌍 Vérification de la LANGUE de la réponse
                    expected_lang = category.get("expected_language")
                    lang_markers = category.get("language_markers", [])
                    if expected_lang and lang_markers:
                        is_correct_lang, lang_confidence, lang_issues = self._check_response_language(
                            api_result["response"], expected_lang, lang_markers
                        )
                        issues.extend(lang_issues)
                        if not is_correct_lang:
                            score = max(0, score - 25)
                            logger.warning(f"❌ Mauvaise langue détectée: {category['category']} (confidence: {lang_confidence:.0%})")
                        else:
                            logger.info(f"✅ Langue correcte: {SUPPORTED_LANGUAGES.get(expected_lang, {}).get('name', expected_lang)} (confidence: {lang_confidence:.0%})")
                    
                    # 🌐 Vérification des DONNÉES TEMPS RÉEL (web search)
                    if category.get("expects_realtime"):
                        response_lower = api_result["response"].lower()
                        data_type = category.get("expected_data_type", "")
                        
                        # Vérifier si des données temps réel sont présentes
                        realtime_indicators = {
                            "weather": ["°c", "°f", "température", "météo", "ensoleillé", "nuageux", "pluie", "humidité", "vent", "degrés"],
                            "crypto": ["€", "$", "bitcoin", "ethereum", "btc", "eth", "prix", "valeur", "cours", "usd", "eur", "crypto"],
                            "news": ["actualité", "news", "dernières", "récent", "aujourd'hui", "annoncé", "publié", "développement", "rapport"],
                            "finance": ["€", "$", "or", "argent", "cac", "bourse", "indice", "action", "marché", "points"],
                            "local": ["adresse", "horaire", "restaurant", "transport", "bus", "métro", "rue", "avenue", "situé", "quartier", "place"],
                            "web": ["2024", "2025", "récent", "nouveau", "dernière", "sortie", "actuel", "moment"]
                        }
                        
                        indicators = realtime_indicators.get(data_type, [])
                        found_indicators = sum(1 for ind in indicators if ind in response_lower)
                        
                        if found_indicators >= 1:
                            logger.info(f"✅ Données temps réel détectées pour {category['category']}")
                        else:
                            issues.append(f"❌ Pas de données temps réel détectées ({data_type})")
                            score = max(0, score - 20)
                    
                    # 📚 Vérification des SOURCES
                    if category.get("expects_sources"):
                        source_indicators = ["source", "référence", "http", "www", "site", "lien", "selon"]
                        if not any(ind in api_result["response"].lower() for ind in source_indicators):
                            issues.append("⚠️ Pas de sources mentionnées")
                            score = max(0, score - 15)
                    
                    if score >= 80:
                        status = TestStatus.SUCCESS.value
                    elif score >= 60:
                        status = TestStatus.WARNING.value
                    else:
                        status = TestStatus.ERROR.value
                    
                    test_result = TestResult(
                        test_name=category["category"],
                        status=status,
                        query=query,
                        response=api_result["response"][:500] + "..." if len(api_result["response"]) > 500 else api_result["response"],
                        response_time_ms=api_result["elapsed_ms"],
                        issues=issues,
                        score=max(0, min(100, score)),
                        ai_evaluation=ai_eval,
                        timestamp=datetime.now().isoformat()
                    )
                else:
                    test_result = TestResult(
                        test_name=category["category"],
                        status=TestStatus.CRITICAL.value,
                        query=query,
                        response=f"ERROR: {api_result.get('error', 'Unknown')}",
                        response_time_ms=api_result["elapsed_ms"],
                        issues=[f"API Error: {api_result.get('error', 'Unknown')}"],
                        score=0,
                        ai_evaluation="Erreur API",
                        timestamp=datetime.now().isoformat()
                    )
                
                results.append(test_result)
                await asyncio.sleep(1.5)  # Pause entre les tests
                
            except Exception as e:
                logger.error(f"Test error: {e}")
        
        # 3. Test de répétition
        logger.info("Testing repetition handling...")
        repetition_results = await self._test_repetition()
        results.extend(repetition_results)
        
        # 4. Calculs des scores
        if not results:
            results.append(TestResult(
                test_name="error",
                status=TestStatus.CRITICAL.value,
                query="N/A",
                response="Aucun test exécuté",
                response_time_ms=0,
                issues=["Aucune question n'a pu être générée"],
                score=0,
                ai_evaluation="Échec complet",
                timestamp=datetime.now().isoformat()
            ))
        
        avg_score = sum(r.score for r in results) / len(results)
        passed = sum(1 for r in results if r.score >= 80)
        warning = sum(1 for r in results if 60 <= r.score < 80)
        failed = sum(1 for r in results if r.score < 60)
        
        # 5. Analyse IA globale
        ai_analysis = await self._generate_analysis(results)
        
        # 6. Recommandations
        recommendations = self._generate_recommendations(results)
        
        # 7. Statut global
        if avg_score >= 85:
            overall_status = TestStatus.SUCCESS.value
        elif avg_score >= 65:
            overall_status = TestStatus.WARNING.value
        elif avg_score >= 40:
            overall_status = TestStatus.ERROR.value
        else:
            overall_status = TestStatus.CRITICAL.value
        
        duration = asyncio.get_event_loop().time() - start_time
        
        report = TestReport(
            report_id=hashlib.md5(datetime.now().isoformat().encode()).hexdigest()[:12],
            timestamp=datetime.now().isoformat(),
            overall_status=overall_status,
            overall_score=round(avg_score),
            tests_passed=passed,
            tests_failed=failed,
            tests_warning=warning,
            test_results=[asdict(r) for r in results],
            ai_analysis=ai_analysis,
            recommendations=recommendations,
            duration_seconds=round(duration, 2),
            questions_generated_by_ai=True
        )
        
        self.reports.append(report)
        if len(self.reports) > MAX_REPORTS_STORED:
            self.reports = self.reports[-MAX_REPORTS_STORED:]
        
        self.last_test_time = datetime.now()
        
        logger.info(f"🧪 IA-vs-IA test completed: {overall_status} (score: {avg_score:.0f}/100) - {len(results)} tests")
        
        return report
    
    async def _generate_analysis(self, results: List[TestResult]) -> str:
        """Génère une analyse IA des résultats."""
        try:
            summary = f"""Résultats des tests:
- Score moyen: {sum(r.score for r in results) / len(results):.0f}/100
- Tests réussis: {sum(1 for r in results if r.score >= 80)}
- Tests warning: {sum(1 for r in results if 60 <= r.score < 80)}
- Tests échoués: {sum(1 for r in results if r.score < 60)}

Problèmes détectés:
{chr(10).join(f'- {r.test_name}: {r.issues}' for r in results if r.issues)}

Évaluations IA:
{chr(10).join(f'- {r.test_name}: {r.ai_evaluation}' for r in results[:5])}"""

            analysis = await self._call_ai_router(
                prompt=f"Analyse ces résultats de test et donne un rapport concis en 5 points:\n\n{summary}",
                system_prompt="Tu es un expert QA. Donne une analyse technique et des recommandations.",
                max_tokens=400
            )
            
            return analysis
        except Exception as e:
            return f"Analyse indisponible: {str(e)}"
    
    def _generate_recommendations(self, results: List[TestResult]) -> List[str]:
        """Génère des recommandations basées sur les résultats."""
        recommendations = []
        
        # Compter les problèmes par type
        issue_counts = {}
        for r in results:
            for issue in r.issues:
                key = issue.split(":")[0].strip()[:30]
                issue_counts[key] = issue_counts.get(key, 0) + 1
        
        for issue, count in sorted(issue_counts.items(), key=lambda x: -x[1]):
            if count >= 2:
                recommendations.append(f"🔧 {issue} (x{count})")
        
        # Recommandations par catégorie
        hallucination_fails = sum(1 for r in results if "hallucination" in r.test_name and r.score < 70)
        if hallucination_fails > 0:
            recommendations.append("🧠 Renforcer l'anti-hallucination")
        
        repetition_fails = sum(1 for r in results if "repetition" in r.test_name and r.score < 70)
        if repetition_fails > 0:
            recommendations.append("🔄 Améliorer la diversification")
        
        avg_score = sum(r.score for r in results) / len(results) if results else 0
        if avg_score < 70:
            recommendations.insert(0, "🚨 Score global faible - action requise")
        
        return recommendations[:10]  # Max 10 recommandations
    
    async def start_background_testing(self):
        """Démarre les tests automatiques."""
        if self.is_running:
            return
        
        self.is_running = True
        logger.info(f"🔄 Starting IA-vs-IA background testing (every {TEST_INTERVAL_MINUTES} min)")
        
        while self.is_running:
            try:
                await self.run_full_test()
            except Exception as e:
                logger.error(f"Background test error: {e}")
            
            await asyncio.sleep(TEST_INTERVAL_MINUTES * 60)
    
    def stop_background_testing(self):
        self.is_running = False
        logger.info("⏹️ Background testing stopped")
    
    def get_latest_report(self) -> Optional[TestReport]:
        return self.reports[-1] if self.reports else None
    
    def get_all_reports(self, limit: int = 10) -> List[TestReport]:
        return self.reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        if not self.reports:
            return {
                "message": "No tests yet",
                "questions_per_test": QUESTIONS_PER_TEST,
                "categories": len(QUESTION_CATEGORIES),
                "mode": "IA-vs-IA"
            }
        
        scores = [r.overall_score for r in self.reports]
        
        return {
            "total_tests": len(self.reports),
            "questions_per_test": QUESTIONS_PER_TEST,
            "categories": len(QUESTION_CATEGORIES),
            "mode": "IA-vs-IA",
            "average_score": round(sum(scores) / len(scores), 1),
            "min_score": min(scores),
            "max_score": max(scores),
            "last_test": self.last_test_time.isoformat() if self.last_test_time else None,
            "is_running": self.is_running,
            "test_interval_minutes": TEST_INTERVAL_MINUTES
        }


# Singleton
chat_tester = ChatTester()
