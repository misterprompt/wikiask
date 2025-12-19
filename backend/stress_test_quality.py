import asyncio
import httpx
import time
import random
import json
from datetime import datetime

# CONFIGURATION
API_URL = "https://universal-api-hub.fly.dev/api/v6/chat" # PROD URL
# API_URL = "http://localhost:8001/api/v6/chat" # LOCAL URL
TOTAL_TESTS = 100 # Scaling up
CONCURRENCY = 4 # Safer for detailed responses

QUESTIONS = [
    "Explique la physique quantique",
    "Qui a gagné la coupe du monde 2022 ?",
    "Recette de la tarte aux pommes",
    "Latest news about Bitcoin",
    "Comment fonctionne un moteur hybride ?",
    "Histoire de la Tour Eiffel",
    "Meilleurs films 2024",
    "Symptômes de la grippe",
    "Voyage au Japon conseils",
    "Pourquoi le ciel est bleu ?",
    "Difference between AI and ML",
    "Biographie de Elon Musk",
    "Climat en France en décembre",
    "Prix de l'immobilier à Paris",
    "Top 10 programming languages",
    "Causes de la première guerre mondiale",
    "Bienfaits du yoga",
    "Comment apprendre le piano ?",
    "Dernières découvertes spatiales",
    "Futur de la voiture électrique"
]

async def stress_worker(worker_id, queue, results):
    async with httpx.AsyncClient(timeout=60.0) as client:
        while not queue.empty():
            query_id, query = await queue.get()
            print(f"Worker {worker_id} starting test {query_id}: {query}")
            
            start_time = time.time()
            try:
                # Streaming request
                full_response = ""
                async with client.stream("GET", f"{API_URL}?message={query}&conversation_id=stress_{query_id}&lang=fr&mode=speed") as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            try:
                                data = json.loads(line[6:])
                                if data["type"] == "chunk":
                                    full_response += data["value"]
                            except:
                                pass
                
                duration = time.time() - start_time
                word_count = len(full_response.split())
                
                # Critères de succès ajustés pour CONTENU RICHE
                success = duration < 30 and word_count > 100 # More lenient on time, stricter on length
                
                result = {
                    "id": query_id,
                    "query": query,
                    "duration": round(duration, 2),
                    "words": word_count,
                    "success": success,
                    "preview": full_response[:100] + "..."
                }
                
                results.append(result)
                print(f"✅ Test {query_id} done in {duration:.2f}s ({word_count} words)")
                
            except Exception as e:
                print(f"❌ Test {query_id} failed: {e}")
                results.append({
                    "id": query_id,
                    "query": query,
                    "duration": 0,
                    "words": 0,
                    "success": False,
                    "error": str(e)
                })
            finally:
                queue.task_done()

async def main():
    print(f"🚀 STARTING STRESS TEST: {TOTAL_TESTS} requests...")
    
    queue = asyncio.Queue()
    results = []
    
    # Fill queue
    for i in range(TOTAL_TESTS):
        q = QUESTIONS[i % len(QUESTIONS)]
        queue.put_nowait((i+1, q))
    
    # Start workers
    start_global = time.time()
    workers = [asyncio.create_task(stress_worker(i, queue, results)) for i in range(CONCURRENCY)]
    
    await queue.join()
    for w in workers:
        w.cancel()
        
    total_time = time.time() - start_global
    
    # REPORT GENERATION
    success_count = sum(1 for r in results if r["success"])
    avg_duration = sum(r["duration"] for r in results if r["success"]) / (success_count or 1)
    avg_words = sum(r["words"] for r in results if r["success"]) / (success_count or 1)
    
    report = f"""# 📊 WikiAsk Quality Stress Test Report
    
**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Total Tests:** {TOTAL_TESTS}
**Concurrency:** {CONCURRENCY}

## 📈 Summary
- **Success Rate:** {success_count}/{TOTAL_TESTS} ({success_count/TOTAL_TESTS*100:.1f}%)
- **Avg Response Time:** {avg_duration:.2f}s
- **Avg Content Length:** {avg_words:.0f} words
- **Total Duration:** {total_time:.2f}s

## 🏆 Quality Metrics
- **Speed:** {'⚡ EXCELLENT' if avg_duration < 10 else ('🟢 GOOD' if avg_duration < 20 else '🔴 SLOW')}
- **Content Depth:** {'📚 RICH' if avg_words > 200 else ('📝 DECENT' if avg_words > 100 else '📉 THIN')}

## 🔍 Detailed Samples
| ID | Query | Time | Words | Status |
|----|-------|------|-------|--------|
"""
    
    for r in results[:20]:
        status = "✅" if r["success"] else "❌"
        report += f"| {r['id']} | {r['query']} | {r['duration']}s | {r['words']} | {status} |\n"
        
    with open("QUALITY_REPORT.md", "w", encoding="utf-8") as f:
        f.write(report)
        
    print(f"\n✨ Report generated: QUALITY_REPORT.md")

if __name__ == "__main__":
    asyncio.run(main())
