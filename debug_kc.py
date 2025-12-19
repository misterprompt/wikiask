import asyncio
import os
import sys

sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.interfaces.knowledge import KnowledgeInterface

async def test_knowledge():
    print(f"🔍 TEST KNOWLEDGE (le coupable présumé)...")
    
    k = KnowledgeInterface()
    # On simule ce qui a fait planter l'app
    data = await k.fetch_deep_data("diabete", {"lang": "fr"}) 
    print(f"👉 SUCCESS: {data.get('success')}")
    print(f"👉 SOURCES: {data.get('sources')}")

if __name__ == "__main__":
    asyncio.run(test_knowledge())
