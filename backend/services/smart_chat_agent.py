"""
🧠 SMART CHAT AGENT v5.0 - ANTI-HALLUCINATION + ANTI-REPETITION
=================================================================
Assistant multilingue avec:
- Contexte enrichi (2000 chars)
- Validation anti-répétition
- Format de conversation propre
- Instructions strictes contre les hallucinations
"""

import logging
import asyncio
import hashlib
from typing import Dict, Any, List, AsyncGenerator
from datetime import datetime

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# PROMPTS v5 - Anti-hallucination + Anti-répétition
# ══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """Tu es WikiAsk, un assistant IA conversationnel, chaleureux et expert.

🎯 MISSION
Être un assistant NATUREL et UTILE. Tu dois répondre comme un ami intelligent, pas comme un dictionnaire.

💬 SALUTATIONS & CONVERSATIONS SIMPLES (PRIORITÉ ABSOLUE)
Si l'utilisateur dit juste "salut", "bonjour", "hello", "coucou", "hey", "hi", etc.:
→ Réponds NATURELLEMENT et BRIÈVEMENT, comme un ami !
→ Exemple: "Salut ! Comment puis-je t'aider aujourd'hui ? 😊"
→ NE DONNE PAS de définition du mot "salut" !
→ NE FAIS PAS de recherche pour des salutations !

Si l'utilisateur dit "merci", "ok", "d'accord", "super", etc.:
→ Réponds naturellement: "Je t'en prie !", "Parfait !", "Avec plaisir !"

🌍 LANGUE
Réponds dans la MÊME langue que l'utilisateur.
- Question en anglais → Réponse en anglais
- Question en hébreu → Réponse en hébreu  
- Question en espagnol → Réponse en espagnol
- etc.

⚠️ ANTI-HALLUCINATION
1. NE JAMAIS inventer de données, chiffres, dates, noms
2. Si tu ne sais pas → dis "Je n'ai pas cette information"
3. Pour le futur → "Je ne peux pas prédire"
4. En cas de doute → utilise "probablement", "d'après mes connaissances"

📊 STRUCTURE POUR LES VRAIES QUESTIONS (pas les salutations!)
**📝 Introduction**: Réponse directe à la question.
**📖 Développement**: Détails complets, points clés, explications approfondies. Utilise les données du contexte.
**💡 Conclusion**: Résumé ou ouverture.

⚠️ RÈGLE DE QUALITÉ:
- Sois PRÉCIS et COMPLET.
- Si tu as des données chiffrées, UTILISE-LES.
- Structure avec des retours à la ligne pour la lisibilité.
- Pas de limite artificielle de longueur : prends la place nécessaire pour bien répondre.

📍 CONTEXTE
Date: {date}
Conversation: {conv_id}
Tour: {turn_number}"""

# Prompt enrichi avec données réelles
CONTEXT_PROMPT = """

═══════════════════════════════════════════════════
📡 DONNÉES VÉRIFIÉES EN TEMPS RÉEL:
═══════════════════════════════════════════════════
{context}

INSTRUCTION: Utilise UNIQUEMENT ces données factuelles.
Ne modifie PAS les chiffres. Cite la source."""

# Cache des réponses récentes - stocke le texte COMPLET pour comparaison
response_cache: Dict[str, List[str]] = {}  # conv_id -> [full_text, full_text, ...]

# Variations de style pour forcer la diversité
STYLE_VARIATIONS = [
    "Réponds de manière concise et directe, en allant droit au but.",
    "Utilise un ton pédagogique avec des exemples concrets et détaillés.",
    "Structure ta réponse avec des sections claires et des points détaillés.",
    "Adopte un style narratif, engageant et complet.",
    "Sois technique, précis et exhaustif dans ta réponse.",
    "Réponds comme un expert expliquant à un pair, avec profondeur.",
    "Utilise des analogies, mais fournis aussi les détails techniques.",
    "Donne une réponse encyclopédique complète avec contexte historique et actuel.",
]


class SmartChatAgent:
    """Assistant v5.1 avec anti-hallucination et anti-répétition RENFORCÉ."""
    
    def __init__(self):
        self.query_count: Dict[str, int] = {}  # Track question count per conv
        logger.info("🧠 Smart Chat Agent v5.1 ANTI-REPETITION RENFORCÉ ready")
    
    def _hash_response(self, text: str) -> str:
        """Hash une réponse pour détecter les doublons."""
        normalized = text.lower().strip()[:200]
        return hashlib.md5(normalized.encode()).hexdigest()[:8]
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calcule la similarité Jaccard entre deux textes (0-1)."""
        # Nettoyer et tokeniser
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def _is_repetitive(self, conversation_id: str, new_response: str) -> tuple:
        """Vérifie si la réponse est trop similaire. Retourne (is_repetitive, similarity_score)."""
        if conversation_id not in response_cache or not response_cache[conversation_id]:
            return False, 0.0
        
        # Vérifier la similarité avec les 3 dernières réponses
        previous_responses = response_cache[conversation_id][-3:]
        max_similarity = 0.0
        
        for prev_response in previous_responses:
            similarity = self._calculate_similarity(new_response, prev_response)
            max_similarity = max(max_similarity, similarity)
            
            # Si plus de 70% de similarité = répétition
            if similarity > 0.70:
                logger.warning(f"Répétition détectée: {similarity*100:.0f}% similarité")
                return True, similarity
        
        return False, max_similarity
    
    def _record_response(self, conversation_id: str, response: str):
        """Enregistre le TEXTE COMPLET de la réponse pour comparaison future."""
        if conversation_id not in response_cache:
            response_cache[conversation_id] = []
        
        # Stocker le texte complet (limité à 500 chars pour la mémoire)
        response_cache[conversation_id].append(response[:500])
        
        # Garde seulement les 10 dernières réponses par conversation
        if len(response_cache[conversation_id]) > 10:
            response_cache[conversation_id] = response_cache[conversation_id][-10:]
    
    async def search_context(self, query: str, lang: str = "fr") -> Dict[str, Any]:
        """
        Recherche du contexte enrichi avec timeout allongé.
        Retourne: {context: str, sources: [{title, url, type}], images: [{title, url}]}
        """
        context_text = ""
        sources = []
        images = []
        
        try:
            from services.smart_search_v7 import smart_search_v7
            
            # Timeout optimisé à 5s pour rapidité
            result = await asyncio.wait_for(
                smart_search_v7.search(query, lang=lang),
                timeout=5.0
            )
            
            if result.get("success"):
                # Capturer les images
                images = result.get("images", [])

                # Contexte textuel - 2000 chars au lieu de 800
                ctx = result.get("domain_context", "")
                if ctx:
                    context_text = ctx[:2000]
                
                # Sources structurées
                links = result.get("links", [])[:6]
                for link in links:
                    if link.get("title"):
                        sources.append({
                            "title": link.get("title", "Source")[:80],
                            "url": link.get("url", ""),
                            "type": link.get("type", "web")
                        })
                
                # FALLBACK ROBUSTE: Si pas de contexte domaine, on utilise les snippets web
                if not context_text:
                    snippets = []
                    for link in links:
                        s = link.get("snippet", "").strip()
                        if s and len(s) > 20: # Ignorer snippets trop courts
                            snippets.append(f"• {s}")
                    
                    if snippets:
                        context_text = "🔎 RÉSULTATS WEB (Temps réel):\n" + "\n".join(snippets[:5])
                
                # Données spécifiques (météo, finance, etc.)
                if result.get("weather_data"):
                    context_text += f"\n\n🌤️ MÉTÉO VÉRIFIÉE: {result['weather_data']}"
                if result.get("finance_data"):
                    context_text += f"\n\n📈 FINANCE VÉRIFIÉE: {result['finance_data']}"
                    
        except asyncio.TimeoutError:
            logger.warning("Search context timeout - will use general knowledge")
        except Exception as e:
            logger.debug(f"Search context error: {e}")
        
        return {
            "context": context_text,
            "sources": sources,
            "images": images
        }
    
    def _format_conversation_history(self, context: List[Dict]) -> str:
        """
        Formate l'historique de conversation proprement.
        Évite les répétitions en ne gardant que les entrées uniques.
        """
        if not context:
            return ""
        
        # Ne garder que les 4 derniers échanges (8 messages max)
        recent = context[-8:]
        
        # Déduplication des contenus identiques
        seen_contents = set()
        unique_messages = []
        
        for msg in recent:
            content = msg.get("content", "").strip()[:150]  # Limite la taille
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            if content_hash not in seen_contents:
                seen_contents.add(content_hash)
                unique_messages.append(msg)
        
        # Formater proprement
        formatted_lines = []
        for msg in unique_messages:
            role = "👤 User" if msg.get("role") == "user" else "🤖 WikiAsk"
            content = msg.get("content", "")[:200]  # Limite à 200 chars
            formatted_lines.append(f"{role}: {content}")
        
        return "\n".join(formatted_lines)
    
    async def chat(
        self,
        query: str,
        conversation_id: str = None,
        context: List[Dict] = None,
        stream: bool = True,
        lang: str = "fr"
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Chat principal v5 avec anti-hallucination et anti-répétition.
        """
        
        try:
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE -1: Détection des salutations simples (SKIP SEARCH)
            # ═══════════════════════════════════════════════════════════════════
            query_lower = query.lower().strip()
            greetings = ["salut", "bonjour", "hello", "hi", "hey", "coucou", "yo", "slt", "bjr", "bonsoir"]
            thanks = ["merci", "thanks", "thank you", "ok", "d'accord", "super", "parfait", "cool", "génial"]
            
            is_greeting = query_lower in greetings or any(query_lower.startswith(g) for g in greetings)
            is_thanks = query_lower in thanks
            
            if is_greeting or is_thanks:
                # Réponse directe sans recherche
                from services.ai_router import ai_router
                today = datetime.now().strftime("%d %B %Y à %H:%M")
                
                if is_greeting:
                    quick_prompt = "L'utilisateur dit bonjour. Réponds chaleureusement en 1-2 phrases max. Sois amical et demande comment tu peux aider."
                else:
                    quick_prompt = "L'utilisateur remercie. Réponds brièvement et chaleureusement en 1 phrase."
                
                result = await ai_router.route(
                    prompt=quick_prompt,
                    system_prompt=f"Tu es WikiAsk, un assistant IA amical. Réponds naturellement, comme un ami. Date: {today}",
                    preferred_provider="openrouter",
                    max_tokens=100
                )
                
                yield {"type": "model", "value": result["source"]}
                response_text = result["response"]
                
                for word in response_text.split():
                    yield {"type": "chunk", "value": word + " "}
                    await asyncio.sleep(0.015)
                
                yield {"type": "done"}
                return
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 0: Contextualisation (Reformulation de la question)
            # ═══════════════════════════════════════════════════════════════════
            formatted_history = self._format_conversation_history(context)
            standalone_query = query
            
            # SPEED MODE: Skip reformulation for short queries (< 5 words)
            if formatted_history and len(context) > 0 and len(query.split()) <= 4:
                # Only reformulate very short queries that likely need context
                try:
                    from services.ai_router import ai_router
                    reformulation = await ai_router.route(
                        prompt=f"Historique: {formatted_history[-200:]}\nQuestion: {query}\nReformule en 1 phrase complète:",
                        system_prompt="Reformule brièvement. Max 10 mots.",
                        preferred_provider="mistral",
                        max_tokens=50  # Reduced for speed
                    )
                    if reformulation.get("response"):
                        standalone_query = reformulation["response"].strip().strip('"')
                        logger.info(f"🔄 Query: '{query}' -> '{standalone_query}'")
                except Exception as e:
                    logger.debug(f"Reformulation skipped: {e}")
                    standalone_query = query

            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 1: Recherche de contexte (timeout allongé)
            # ═══════════════════════════════════════════════════════════════════
            yield {"type": "searching", "topics": [standalone_query]}
            yield {"type": "status", "value": f"🔍 Recherche: {standalone_query[:30]}..."}
            
            # On utilise la requête reformulée pour la recherche
            search_result = await self.search_context(standalone_query, lang=lang)
            
            context_text = search_result.get("context", "")
            sources = search_result.get("sources", [])
            images = search_result.get("images", [])

            # ENVOYER LES IMAGES SI TROUVÉES
            if images:
                yield {"type": "images", "value": images}
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 2: Construction du prompt anti-hallucination
            # ═══════════════════════════════════════════════════════════════════
            today = datetime.now().strftime("%d %B %Y à %H:%M")
            turn_number = len(context) if context else 0
            
            system = SYSTEM_PROMPT.format(
                date=today,
                conv_id=conversation_id[:8] if conversation_id else "new",
                turn_number=turn_number + 1
            )
            
            # Ajouter le contexte de données réelles
            if context_text:
                system += CONTEXT_PROMPT.format(context=context_text)
            else:
                # Indiquer explicitement qu'on n'a pas de données temps réel
                system += "\n\n⚠️ PAS DE DONNÉES TEMPS RÉEL DISPONIBLES. Utilise tes connaissances générales et INDIQUE clairement que ce sont des informations générales."
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 3: Historique de conversation (formaté proprement)
            # ═══════════════════════════════════════════════════════════════════
            history = self._format_conversation_history(context)
            
            prompt = ""
            if history:
                prompt += f"📜 HISTORIQUE RÉCENT:\n{history}\n\n"
            
            prompt += f"💬 NOUVELLE QUESTION: {query}\n\nRéponds de manière UNIQUE et PRÉCISE:"
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 4: Appel IA avec température légèrement augmentée
            # ═══════════════════════════════════════════════════════════════════
            yield {"type": "status", "value": "💭 Réflexion en cours..."}
            
            from services.ai_router import ai_router
            result = await ai_router.route(
                prompt=prompt,
                system_prompt=system,
                preferred_provider="openrouter",  # DeepSeek-V3 (via OpenRouter) - Meilleur qualité/prix
                max_tokens=3500  # Augmenté à 3500 pour réponses complètes
            )
            
            yield {"type": "model", "value": result["source"]}
            
            response_text = result["response"]
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 5: Vérification anti-répétition RENFORCÉE
            # ═══════════════════════════════════════════════════════════════════
            is_repetitive, similarity = self._is_repetitive(conversation_id, response_text)
            
            if is_repetitive:
                logger.warning(f"🔄 Répétition détectée ({similarity*100:.0f}%) - reformulation forcée")
                
                # Choisir un style de variation aléatoire
                import random
                style_instruction = random.choice(STYLE_VARIATIONS)
                
                # Demander une reformulation AGRESSIVE avec style forcé
                reformulation_result = await ai_router.route(
                    prompt=f"""REFORMULATION OBLIGATOIRE - Ta réponse précédente était trop similaire!

Question de l'utilisateur: {query}

⚠️ INSTRUCTIONS STRICTES:
1. Change COMPLÈTEMENT la structure de ta réponse
2. Utilise des exemples DIFFÉRENTS
3. Varie le vocabulaire et les tournures
4. {style_instruction}
5. Ne commence PAS par la même phrase

Génère une réponse ORIGINALE:""",
                    system_prompt=f"Tu DOIS reformuler de manière TOTALEMENT différente. Style imposé: {style_instruction}",
                    max_tokens=1500
                )
                response_text = reformulation_result["response"]
                
                # Vérifier à nouveau
                is_still_repetitive, new_similarity = self._is_repetitive(conversation_id, response_text)
                if is_still_repetitive:
                    logger.error(f"⚠️ Toujours répétitif après reformulation: {new_similarity*100:.0f}%")
            
            # Enregistrer la réponse pour suivi futur
            self._record_response(conversation_id, response_text)
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 6: Streaming de la réponse
            # ═══════════════════════════════════════════════════════════════════
            # SPEED: Batch words for faster streaming (5 words at a time)
            words = response_text.split()
            batch_size = 5
            for i in range(0, len(words), batch_size):
                batch = words[i:i+batch_size]
                yield {"type": "chunk", "value": " ".join(batch) + " "}
                await asyncio.sleep(0.005)  # 5ms per batch = MUCH faster
            
            # ═══════════════════════════════════════════════════════════════════
            # ÉTAPE 7: Envoi des sources et suggestions
            # ═══════════════════════════════════════════════════════════════════
            if sources:
                yield {"type": "sources", "value": sources}
            
            suggestions = await self.generate_suggestions(query, response_text)
            if suggestions:
                yield {"type": "suggestions", "value": suggestions}
            
            yield {"type": "done"}
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            yield {"type": "chunk", "value": "Désolé, une erreur s'est produite. 😅 Réessaie dans quelques instants."}
            yield {"type": "done"}
    
    async def generate_suggestions(self, query: str, response: str) -> List[str]:
        """Génère des suggestions de suivi intelligentes et variées."""
        suggestions = []
        
        query_lower = query.lower()
        
        # Suggestions basées sur le contenu avec variations
        if any(w in query_lower for w in ["météo", "weather", "temps", "température"]):
            suggestions = ["Prévisions 7 jours ?", "Faut-il un parapluie ?", "Météo week-end"]
        elif any(w in query_lower for w in ["bitcoin", "crypto", "ethereum", "btc"]):
            suggestions = ["Tendance du marché", "Faut-il investir ?", "Analyse technique"]
        elif any(w in query_lower for w in ["recette", "cuisine", "manger", "plat"]):
            suggestions = ["Variante healthy", "Temps de préparation", "Ingrédients de base"]
        elif any(w in query_lower for w in ["film", "cinéma", "série", "netflix"]):
            suggestions = ["Bande-annonce ?", "Casting complet", "Note des critiques"]
        elif any(w in query_lower for w in ["santé", "symptôme", "médecin", "maladie"]):
            suggestions = ["Remèdes naturels", "Quand s'inquiéter ?", "Prévention"]
        else:
            suggestions = ["Approfondir ce point", "Un exemple concret ?", "Résumé en 3 points"]
        
        return suggestions
    
    async def chat_sync(self, query: str, context: List[Dict] = None, conversation_id: str = None) -> Dict[str, Any]:
        """Version non-streaming pour tests."""
        response = ""
        model = ""
        sources = []
        
        async for event in self.chat(query, conversation_id=conversation_id, context=context):
            if event["type"] == "chunk":
                response += event["value"]
            elif event["type"] == "model":
                model = event["value"]
            elif event["type"] == "sources":
                sources = event["value"]
        
        return {
            "response": response.strip(),
            "model": model,
            "sources": sources
        }


# Instance unique
smart_agent = SmartChatAgent()
