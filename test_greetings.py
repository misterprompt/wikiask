"""Test salutations naturelles"""
import asyncio
import httpx
import json
import time

async def test_greetings():
    print("🧪 TEST SALUTATIONS NATURELLES")
    print("=" * 50)
    
    tests = ["salut", "bonjour", "merci", "hello"]
    conv_id = f"test_greetings_{int(time.time())}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for msg in tests:
            print(f"\n👤 {msg}")
            response = ""
            model = ""
            
            async with client.stream("GET", "http://localhost:8001/api/v6/chat",
                params={"message": msg, "conversation_id": conv_id, "lang": "fr"}
            ) as r:
                async for line in r.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])
                            if data.get("type") == "chunk":
                                response += data.get("value", "")
                            elif data.get("type") == "model":
                                model = data.get("value", "")
                        except:
                            pass
            
            print(f"🤖 [{model}] {response}")

if __name__ == "__main__":
    asyncio.run(test_greetings())
