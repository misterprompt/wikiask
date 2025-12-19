"""
🔬 TEST QUALITÉ DEEP SEARCH - 15 Questions Aléatoires
======================================================
Objectifs:
1. Vérifier l'absence de HORS-SUJET
2. Vérifier un contenu de QUALITÉ EXCEPTIONNELLE
3. Vérifier les sources et citations
4. Gestion multilingue
"""

import asyncio
import httpx
import json
import time
import random
from datetime import datetime

# Questions variées pour tester différents domaines et langues
DEEP_SEARCH_QUESTIONS = [
    # 🔬 Sciences
    {"q": "Comment fonctionne l'ARN messager dans les vaccins ?", "lang": "fr", "domain": "Health/Science"},
    {"q": "What is quantum entanglement and its applications?", "lang": "en", "domain": "Physics"},
    {"q": "Quels sont les effets du changement climatique sur les océans ?", "lang": "fr", "domain": "Environment"},
    
    # 💻 Technologie
    {"q": "Comment fonctionne l'algorithme de recommandation de YouTube ?", "lang": "fr", "domain": "Tech/AI"},
    {"q": "What are the differences between SQL and NoSQL databases?", "lang": "en", "domain": "Tech"},
    {"q": "Explain transformer architecture in machine learning", "lang": "en", "domain": "AI/ML"},
    
    # 📈 Finance/Économie
    {"q": "Qu'est-ce que la blockchain et comment fonctionne-t-elle ?", "lang": "fr", "domain": "Tech/Finance"},
    {"q": "What causes inflation and how do central banks control it?", "lang": "en", "domain": "Economics"},
    
    # 🏥 Santé
    {"q": "Quels sont les symptômes et traitements de la maladie d'Alzheimer ?", "lang": "fr", "domain": "Health"},
    {"q": "What is the gut-brain connection and how does it affect mental health?", "lang": "en", "domain": "Health"},
    
    # 🌍 Géopolitique/Histoire
    {"q": "Quelles sont les causes de la Première Guerre mondiale ?", "lang": "fr", "domain": "History"},
    {"q": "What are the main challenges facing the European Union today?", "lang": "en", "domain": "Politics"},
    
    # 🎓 Éducation/Culture
    {"q": "Comment apprendre une nouvelle langue efficacement ?", "lang": "fr", "domain": "Education"},
    {"q": "What is the philosophy of stoicism and its modern applications?", "lang": "en", "domain": "Philosophy"},
    
    # 🌐 Multilingue (autres langues)
    {"q": "¿Cuáles son los beneficios de la meditación mindfulness?", "lang": "es", "domain": "Health/Wellness"},
]

API_URL = "http://localhost:8001/api/v6/deep-search"

def analyze_quality(response_data: dict, question: str) -> dict:
    """Analyse la qualité de la réponse Deep Search."""
    analysis = {
        "has_synthesis": False,
        "synthesis_length": 0,
        "has_sources": False,
        "sources_count": 0,
        "providers_count": 0,
        "has_academic_table": False,
        "has_faq": False,
        "confidence_score": 0,
        "off_topic_detected": False,
        "off_topic_reasons": [],
        "quality_score": 0,  # 0-100
        "issues": []
    }
    
    # Extraire les données
    synthesis = response_data.get("synthesis", {}).get("text", "")
    sources = response_data.get("references", {}).get("sources", [])
    confidence = response_data.get("confidence", {})
    academic_table = response_data.get("academic_table", {}).get("markdown", "")
    faq = response_data.get("faq", {}).get("text", "")
    orchestration = response_data.get("orchestration_done", {})
    
    # 1. Vérifier la synthèse
    if synthesis:
        analysis["has_synthesis"] = True
        analysis["synthesis_length"] = len(synthesis)
        
        # Vérifier la longueur minimale (500+ mots attendus)
        word_count = len(synthesis.split())
        if word_count < 300:
            analysis["issues"].append(f"Synthèse trop courte: {word_count} mots (minimum 300)")
        
        # Vérifier la structure (titres markdown)
        if "##" not in synthesis:
            analysis["issues"].append("Pas de structure Markdown détectée (##)")
    else:
        analysis["issues"].append("Aucune synthèse générée")
    
    # 2. Vérifier les sources
    if sources:
        analysis["has_sources"] = True
        analysis["sources_count"] = len(sources)
        if len(sources) < 5:
            analysis["issues"].append(f"Peu de sources: {len(sources)} (minimum 5)")
    else:
        analysis["issues"].append("Aucune source trouvée")
    
    # 3. Vérifier les providers
    providers = orchestration.get("providers_list", [])
    analysis["providers_count"] = len(providers)
    if len(providers) < 5:
        analysis["issues"].append(f"Peu de providers: {len(providers)} (minimum 5)")
    
    # 4. Tableau académique
    if academic_table and len(academic_table) > 50:
        analysis["has_academic_table"] = True
    else:
        analysis["issues"].append("Tableau académique manquant ou incomplet")
    
    # 5. FAQ
    if faq and len(faq) > 50:
        analysis["has_faq"] = True
    
    # 6. Score de confiance
    analysis["confidence_score"] = confidence.get("score", 0)
    
    # 7. Détection HORS-SUJET (critique!)
    q_lower = question.lower()
    synth_lower = synthesis.lower() if synthesis else ""
    
    # Mots-clés de la question vs contenu
    question_keywords = set(q_lower.split()) - {"le", "la", "les", "de", "du", "des", "un", "une", "et", "ou", "que", "qui", "quoi", "comment", "what", "how", "is", "are", "the", "a", "an", "of", "in", "to"}
    
    # Vérifier si au moins 30% des mots-clés sont dans la synthèse
    if question_keywords:
        matches = sum(1 for kw in question_keywords if kw in synth_lower)
        match_ratio = matches / len(question_keywords)
        if match_ratio < 0.3:
            analysis["off_topic_detected"] = True
            analysis["off_topic_reasons"].append(f"Seulement {int(match_ratio*100)}% des mots-clés de la question trouvés dans la réponse")
    
    # Calcul du score de qualité global
    score = 0
    if analysis["has_synthesis"]:
        score += 25
    if analysis["synthesis_length"] > 1500:
        score += 15
    elif analysis["synthesis_length"] > 800:
        score += 10
    if analysis["has_sources"]:
        score += 15
    if analysis["sources_count"] >= 10:
        score += 10
    if analysis["providers_count"] >= 8:
        score += 10
    if analysis["has_academic_table"]:
        score += 10
    if analysis["has_faq"]:
        score += 5
    if analysis["confidence_score"] >= 70:
        score += 10
    if not analysis["off_topic_detected"]:
        score += 10  # Bonus pour rester sur le sujet
    else:
        score -= 20  # Pénalité sévère pour hors-sujet
    
    analysis["quality_score"] = min(100, max(0, score))
    
    return analysis


async def test_deep_search(index: int, item: dict) -> dict:
    """Teste une question en Deep Search (SSE stream)."""
    query = item["q"]
    lang = item["lang"]
    domain = item["domain"]
    
    print(f"\n{'='*60}")
    print(f"[Test {index+1}/15] Domain: {domain}")
    print(f"Question: {query[:80]}...")
    print(f"{'='*60}")
    
    start_time = time.time()
    collected_data = {}
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("GET", API_URL, params={"q": query, "lang": lang}) as response:
                if response.status_code != 200:
                    print(f"❌ HTTP Error: {response.status_code}")
                    return {"question": query, "success": False, "error": f"HTTP {response.status_code}"}
                
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            event = json.loads(line[6:])
                            event_type = event.get("type", "")
                            event_data = event.get("data", {})
                            
                            # Collecter les données importantes
                            collected_data[event_type] = event_data
                            
                            # Afficher la progression
                            if event_type == "stage":
                                msg = event_data.get("message", "")
                                print(f"  📌 {msg}")
                            elif event_type == "orchestration_done":
                                providers = event_data.get("providers_count", 0)
                                sources = event_data.get("total_sources", 0)
                                print(f"  📊 {providers} providers, {sources} sources")
                            elif event_type == "confidence":
                                score = event_data.get("score", 0)
                                print(f"  📈 Confidence: {score}%")
                            elif event_type == "complete":
                                elapsed = event_data.get("elapsed_ms", 0)
                                print(f"  ✅ Complete in {elapsed}ms")
                        except json.JSONDecodeError:
                            continue
        
        elapsed = time.time() - start_time
        
        # Analyser la qualité
        analysis = analyze_quality(collected_data, query)
        
        # Résumé de l'analyse
        print(f"\n  📋 ANALYSE QUALITÉ:")
        print(f"     - Score global: {analysis['quality_score']}/100")
        print(f"     - Synthèse: {'✅' if analysis['has_synthesis'] else '❌'} ({analysis['synthesis_length']} chars)")
        print(f"     - Sources: {'✅' if analysis['has_sources'] else '❌'} ({analysis['sources_count']} trouvées)")
        print(f"     - Providers: {analysis['providers_count']}")
        print(f"     - Tableau académique: {'✅' if analysis['has_academic_table'] else '❌'}")
        print(f"     - FAQ: {'✅' if analysis['has_faq'] else '❌'}")
        print(f"     - Hors-sujet: {'⚠️ OUI' if analysis['off_topic_detected'] else '✅ NON'}")
        
        if analysis["issues"]:
            print(f"     ⚠️ Problèmes: {', '.join(analysis['issues'][:3])}")
        
        return {
            "question": query,
            "domain": domain,
            "lang": lang,
            "success": True,
            "elapsed_seconds": round(elapsed, 2),
            "analysis": analysis,
            "raw_data": collected_data
        }
        
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return {"question": query, "success": False, "error": str(e)}


async def main():
    """Lance les tests Deep Search."""
    print("🔬 TEST QUALITÉ DEEP SEARCH - 15 Questions")
    print(f"🕐 Démarré à: {datetime.now().strftime('%H:%M:%S')}")
    print("="*60)
    
    results = []
    
    # Mélanger les questions pour les rendre aléatoires
    questions = DEEP_SEARCH_QUESTIONS.copy()
    random.shuffle(questions)
    
    for i, item in enumerate(questions):
        result = await test_deep_search(i, item)
        results.append(result)
        
        # Pause entre les requêtes pour ne pas surcharger
        if i < len(questions) - 1:
            await asyncio.sleep(2)
    
    # ══════════════════════════════════════════════════════════════
    # RAPPORT FINAL
    # ══════════════════════════════════════════════════════════════
    print("\n\n" + "="*80)
    print("📊 RAPPORT FINAL DE QUALITÉ DEEP SEARCH")
    print("="*80)
    
    successful = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]
    
    print(f"\n✅ Réussis: {len(successful)}/15")
    print(f"❌ Échoués: {len(failed)}/15")
    
    if successful:
        # Statistiques globales
        avg_quality = sum(r["analysis"]["quality_score"] for r in successful) / len(successful)
        avg_sources = sum(r["analysis"]["sources_count"] for r in successful) / len(successful)
        avg_providers = sum(r["analysis"]["providers_count"] for r in successful) / len(successful)
        off_topic_count = sum(1 for r in successful if r["analysis"]["off_topic_detected"])
        
        print(f"\n📈 STATISTIQUES:")
        print(f"   - Score qualité moyen: {avg_quality:.1f}/100")
        print(f"   - Sources moyennes: {avg_sources:.1f}")
        print(f"   - Providers moyens: {avg_providers:.1f}")
        print(f"   - Hors-sujet détectés: {off_topic_count}/{len(successful)}")
        
        # Meilleurs et pires résultats
        sorted_by_quality = sorted(successful, key=lambda x: x["analysis"]["quality_score"], reverse=True)
        
        print(f"\n🏆 TOP 3 MEILLEURS:")
        for i, r in enumerate(sorted_by_quality[:3]):
            print(f"   {i+1}. [{r['analysis']['quality_score']}/100] {r['question'][:50]}...")
        
        print(f"\n⚠️ 3 À AMÉLIORER:")
        for i, r in enumerate(sorted_by_quality[-3:]):
            issues = r['analysis']['issues'][:2] if r['analysis']['issues'] else ["Aucun problème majeur"]
            print(f"   {i+1}. [{r['analysis']['quality_score']}/100] {r['question'][:40]}...")
            print(f"      Issues: {', '.join(issues)}")
    
    # Sauvegarder les résultats détaillés
    output_file = "deep_search_quality_report.json"
    with open(output_file, "w", encoding="utf-8") as f:
        # Nettoyer les données pour JSON (enlever les objets non sérialisables)
        clean_results = []
        for r in results:
            clean_r = {
                "question": r.get("question"),
                "domain": r.get("domain"),
                "lang": r.get("lang"),
                "success": r.get("success"),
                "elapsed_seconds": r.get("elapsed_seconds"),
                "error": r.get("error"),
            }
            if r.get("analysis"):
                clean_r["analysis"] = {k: v for k, v in r["analysis"].items() if k != "raw_data"}
            if r.get("raw_data"):
                # Extraire seulement la synthèse et les stats
                clean_r["synthesis_preview"] = r["raw_data"].get("synthesis", {}).get("text", "")[:500]
                clean_r["sources_count"] = len(r["raw_data"].get("references", {}).get("sources", []))
            clean_results.append(clean_r)
        
        json.dump({"timestamp": datetime.now().isoformat(), "results": clean_results}, f, indent=2, ensure_ascii=False)
    
    print(f"\n📁 Rapport détaillé sauvegardé: {output_file}")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(main())
