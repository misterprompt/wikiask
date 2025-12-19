"""
TEST COMPLET QUALITE EXCEPTIONNELLE + PDF
==========================================
15 questions avec analyse de qualite et generation PDF
"""

import asyncio
import httpx
import json
import time
import base64
from datetime import datetime

# Questions variees pour tester
QUESTIONS = [
    {"q": "Qu'est-ce que l'intelligence artificielle ?", "lang": "fr"},
    {"q": "How does photosynthesis work?", "lang": "en"},
    {"q": "Quels sont les bienfaits du sport sur la sante ?", "lang": "fr"},
    {"q": "What is the theory of relativity?", "lang": "en"},
    {"q": "Comment fonctionne le systeme immunitaire ?", "lang": "fr"},
    {"q": "What are renewable energy sources?", "lang": "en"},
    {"q": "Qu'est-ce que le rechauffement climatique ?", "lang": "fr"},
    {"q": "How do vaccines work?", "lang": "en"},
    {"q": "Quelles sont les causes de la pollution ?", "lang": "fr"},
    {"q": "What is machine learning?", "lang": "en"},
    {"q": "Comment fonctionne Internet ?", "lang": "fr"},
    {"q": "What is quantum computing?", "lang": "en"},
    {"q": "Qu'est-ce que la democratie ?", "lang": "fr"},
    {"q": "How does the stock market work?", "lang": "en"},
    {"q": "Quels sont les effets du stress sur le corps ?", "lang": "fr"},
]

# URLs
DEEP_SEARCH_URL = "http://localhost:8001/api/v6/deep-search"
AI_RESEARCH_URL = "http://localhost:8001/api/v6/ai-research"

def analyze_quality(synthesis: str, question: str) -> dict:
    """Analyse la qualite du contenu."""
    analysis = {
        "word_count": len(synthesis.split()) if synthesis else 0,
        "char_count": len(synthesis) if synthesis else 0,
        "has_structure": "##" in synthesis if synthesis else False,
        "has_sources": "[" in synthesis and "]" in synthesis if synthesis else False,
        "has_emoji": any(ord(c) > 127 for c in synthesis[:100]) if synthesis else False,
        "readability_score": 0,
        "issues": []
    }
    
    # Score de qualite
    score = 0
    if analysis["word_count"] >= 300:
        score += 30
    elif analysis["word_count"] >= 150:
        score += 15
    
    if analysis["has_structure"]:
        score += 25
    
    if analysis["has_sources"]:
        score += 20
    
    if analysis["has_emoji"]:
        score += 10
    
    # Verifier l'absence de jargon technique brut
    jargon = ["DOI:", "Auteurs:", "Authors:", "Publisher:", "Article scientifique."]
    jargon_found = sum(1 for j in jargon if j in synthesis) if synthesis else 0
    if jargon_found == 0:
        score += 15
    else:
        analysis["issues"].append(f"Jargon technique trouve: {jargon_found} occurrences")
    
    analysis["readability_score"] = min(100, score)
    
    return analysis


async def test_deep_search(item: dict) -> dict:
    """Teste le Deep Search."""
    query = item["q"]
    lang = item["lang"]
    
    synthesis = ""
    sources_count = 0
    elapsed_ms = 0
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("GET", DEEP_SEARCH_URL, params={"q": query, "lang": lang}) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            event = json.loads(line[6:])
                            event_type = event.get("type", "")
                            event_data = event.get("data", {})
                            
                            if event_type == "synthesis":
                                synthesis = event_data.get("text", "")
                            elif event_type == "references":
                                sources_count = event_data.get("total", 0)
                            elif event_type == "complete":
                                elapsed_ms = event_data.get("elapsed_ms", 0)
                        except:
                            continue
        
        quality = analyze_quality(synthesis, query)
        
        return {
            "question": query,
            "success": True,
            "synthesis_preview": synthesis[:500] if synthesis else "",
            "synthesis_length": len(synthesis),
            "sources_count": sources_count,
            "elapsed_ms": elapsed_ms,
            "quality": quality
        }
        
    except Exception as e:
        return {
            "question": query,
            "success": False,
            "error": str(e)
        }


async def test_ai_research_with_pdf(item: dict) -> dict:
    """Teste le AI Research avec PDF."""
    query = item["q"]
    lang = item["lang"]
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.get(AI_RESEARCH_URL, params={"q": query, "lang": lang})
            
            if response.status_code != 200:
                return {
                    "question": query,
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                }
            
            data = response.json()
            
            report = data.get("report", "")
            pdf_available = data.get("pdf_available", False)
            pdf_size_kb = data.get("pdf_size_kb", 0)
            pdf_base64 = data.get("pdf_base64", "")
            
            # Sauvegarder le PDF si disponible
            pdf_saved = False
            if pdf_base64:
                try:
                    pdf_bytes = base64.b64decode(pdf_base64)
                    safe_name = "".join(c for c in query[:20] if c.isalnum() or c in " ").replace(" ", "_")
                    filename = f"test_pdf_{safe_name}.pdf"
                    with open(filename, "wb") as f:
                        f.write(pdf_bytes)
                    pdf_saved = True
                    print(f"    PDF sauvegarde: {filename} ({pdf_size_kb} KB)")
                except Exception as e:
                    print(f"    Erreur sauvegarde PDF: {e}")
            
            quality = analyze_quality(report, query)
            
            return {
                "question": query,
                "success": True,
                "report_length": len(report),
                "report_preview": report[:500] if report else "",
                "pdf_available": pdf_available,
                "pdf_size_kb": pdf_size_kb,
                "pdf_saved": pdf_saved,
                "sources_count": data.get("sources_count", len(data.get("sources", []))),
                "elapsed_seconds": data.get("total_time_seconds", 0),
                "quality": quality
            }
            
    except Exception as e:
        return {
            "question": query,
            "success": False,
            "error": str(e)
        }


async def main():
    print("=" * 80)
    print("TEST QUALITE EXCEPTIONNELLE + PDF - 15 Questions")
    print(f"Debut: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 80)
    
    # Test 1: Deep Search (5 questions)
    print("\n" + "=" * 40)
    print("PHASE 1: DEEP SEARCH (5 questions)")
    print("=" * 40)
    
    deep_results = []
    for i, item in enumerate(QUESTIONS[:5]):
        print(f"\n[Deep {i+1}/5] {item['q'][:50]}...")
        result = await test_deep_search(item)
        deep_results.append(result)
        
        if result["success"]:
            q = result["quality"]
            print(f"    Qualite: {q['readability_score']}/100")
            print(f"    Mots: {q['word_count']}, Sources: {result['sources_count']}")
            if q["issues"]:
                print(f"    Issues: {q['issues']}")
        else:
            print(f"    ERREUR: {result.get('error', 'Unknown')}")
        
        await asyncio.sleep(2)
    
    # Test 2: AI Research avec PDF (3 questions)
    print("\n" + "=" * 40)
    print("PHASE 2: AI RESEARCH + PDF (3 questions)")
    print("=" * 40)
    
    pdf_results = []
    for i, item in enumerate(QUESTIONS[5:8]):
        print(f"\n[PDF {i+1}/3] {item['q'][:50]}...")
        result = await test_ai_research_with_pdf(item)
        pdf_results.append(result)
        
        if result["success"]:
            q = result["quality"]
            print(f"    Qualite: {q['readability_score']}/100")
            print(f"    PDF dispo: {result['pdf_available']}, Taille: {result['pdf_size_kb']} KB")
        else:
            print(f"    ERREUR: {result.get('error', 'Unknown')}")
        
        await asyncio.sleep(3)
    
    # Rapport final
    print("\n" + "=" * 80)
    print("RAPPORT FINAL")
    print("=" * 80)
    
    # Stats Deep Search
    deep_success = [r for r in deep_results if r["success"]]
    if deep_success:
        avg_quality = sum(r["quality"]["readability_score"] for r in deep_success) / len(deep_success)
        avg_words = sum(r["quality"]["word_count"] for r in deep_success) / len(deep_success)
        print(f"\nDEEP SEARCH:")
        print(f"  Succes: {len(deep_success)}/5")
        print(f"  Qualite moyenne: {avg_quality:.0f}/100")
        print(f"  Mots moyens: {avg_words:.0f}")
    
    # Stats PDF
    pdf_success = [r for r in pdf_results if r["success"]]
    if pdf_success:
        pdf_available = sum(1 for r in pdf_success if r.get("pdf_available"))
        print(f"\nAI RESEARCH + PDF:")
        print(f"  Succes: {len(pdf_success)}/3")
        print(f"  PDFs generes: {pdf_available}/3")
        
        avg_size = sum(r.get("pdf_size_kb", 0) for r in pdf_success) / len(pdf_success)
        print(f"  Taille moyenne PDF: {avg_size:.1f} KB")
    
    # Sauvegarder les resultats
    all_results = {
        "timestamp": datetime.now().isoformat(),
        "deep_search_results": deep_results,
        "pdf_results": pdf_results
    }
    
    with open("quality_test_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResultats sauvegardes: quality_test_results.json")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
