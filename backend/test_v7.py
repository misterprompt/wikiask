import asyncio
import os
from services.smart_search_v7 import smart_search_v7

# Set Dummy Env Vars for testing if needed
# os.environ["GROQ_API_KEY"] = "test" 

async def main():
    print("Testing SmartSearchV7...")
    try:
        # Test Classification
        print("1. Testing Classify...", end=" ")
        cat = await smart_search_v7.classify("bitcoin price")
        print(f"Result: {cat}")

        # Test SearXNG (might fail if URL not reachable)
        print("2. Testing SearXNG...", end=" ")
        links = await smart_search_v7.fetch_searxng("bitcoin", max_results=2)
        print(f"Result len: {len(links)}")

        # Test Full Search
        print("3. Testing Full Search...", end=" ")
        result = await smart_search_v7.search("bitcoin price")
        print(f"Result keys: {result.keys()}")
        print("DONE")

    except Exception as e:
        print(f"\nERROR: {e}")
    finally:
        await smart_search_v7.close()

if __name__ == "__main__":
    asyncio.run(main())
