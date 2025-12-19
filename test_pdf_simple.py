"""Test simple PDF"""
import asyncio
import httpx
import json

async def test_pdf():
    print("Test PDF generation...")
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(
                "http://localhost:8001/api/v6/ai-research",
                params={"q": "Qu'est-ce que l'intelligence artificielle?", "lang": "fr"}
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Success: {data.get('success')}")
                print(f"PDF available: {data.get('pdf_available')}")
                print(f"PDF size: {data.get('pdf_size_kb')} KB")
                print(f"Report length: {len(data.get('report', ''))}")
                
                if data.get("pdf_base64"):
                    import base64
                    pdf_bytes = base64.b64decode(data["pdf_base64"])
                    with open("test_ia.pdf", "wb") as f:
                        f.write(pdf_bytes)
                    print("PDF saved as test_ia.pdf")
            else:
                print(f"Error: {response.text}")
                
    except Exception as e:
        print(f"Exception: {e}")

asyncio.run(test_pdf())
