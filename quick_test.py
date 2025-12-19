# -*- coding: utf-8 -*-
import asyncio
import httpx
import time

API = 'https://universal-api-hub.fly.dev'

async def test():
    async with httpx.AsyncClient() as client:
        print('=== TESTS VITESSE CERVEAU 206 APIs ===')
        
        # Stats
        r = await client.get(f'{API}/api/brain/stats')
        data = r.json()
        print(f'Total APIs: {data["total_apis"]}')
        print()
        
        # Tests
        tests = [
            ('Bitcoin', 'bitcoin price crypto'),
            ('Tech AI', 'intelligence artificielle chatgpt'),
            ('Films', 'movie action cinema'),
            ('Recettes', 'recipe pizza food'),
            ('Voyage', 'travel paris france'),
            ('Gaming', 'video game steam'),
            ('Sante', 'health medicine drug'),
            ('Meteo', 'weather forecast paris'),
        ]
        
        total_time = 0
        total_apis = 0
        
        for name, query in tests:
            start = time.time()
            r = await client.get(f'{API}/api/brain/query', params={'q': query, 'lang': 'fr'}, timeout=30)
            duration = round((time.time() - start) * 1000)
            data = r.json()
            apis = data.get('apis_successful', 0)
            total_time += duration
            total_apis += apis
            print(f'{name:12} | {duration:>5}ms | {apis} APIs')
        
        print()
        print(f'Moyenne: {round(total_time/len(tests))}ms')
        print(f'Total APIs: {total_apis}')
        print('Tests termines!')

asyncio.run(test())
