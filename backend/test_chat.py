"""Test du chat endpoint"""
import asyncio
import httpx

async def test_chat():
    url = "http://localhost:8000/api/v6/chat"
    params = {
        "message": "Bonjour! Quelle est la météo à Paris?",
        "lang": "auto"
    }
    
    print("🧪 Testing chat endpoint...")
    print(f"Message: {params['message']}")
    print("-" * 50)
    
    async with httpx.AsyncClient() as client:
        async with client.stream("GET", url, params=params, timeout=30) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]  # Remove "data: " prefix
                    print(data)
    
    print("-" * 50)
    print("✅ Test complete!")

if __name__ == "__main__":
    asyncio.run(test_chat())
