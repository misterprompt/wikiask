import asyncio
import os
import sys

sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.interfaces.factory import interface_factory

async def test():
    query = "diabete comment soigner"
    print(f"🔍 TEST: '{query}'")
    
    # Force initialize logs
    import logging
    logging.basicConfig(level=logging.INFO)
    
    expert = interface_factory.get_interface(query)
    print(f"👉 EXPERT CHOISI: {expert.DOMAIN_NAME}")
    
    params = expert.extract_params(query)
    print(f"👉 PARAMS: {params}")
    
    data = await expert.fetch_deep_data(query, params)
    print(f"👉 RESULTAT SUCCESS: {data.get('success')}")
    print(f"👉 CONTEXT PREVIEW: {data.get('context', '')[:500]}")

if __name__ == "__main__":
    asyncio.run(test())
