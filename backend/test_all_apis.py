"""
TEST COMPLET - 124 APIs
"""
import asyncio
import httpx
import time

# All APIs to test (simplified URLs)
APIS_TO_TEST = [
    # FINANCE (18)
    ("coingecko", "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"),
    ("coincap", "https://api.coincap.io/v2/assets?limit=1"),
    ("coinpaprika", "https://api.coinpaprika.com/v1/tickers?limit=1"),
    ("coinlore", "https://api.coinlore.net/api/tickers/?limit=1"),
    ("coindesk", "https://api.coindesk.com/v1/bpi/currentprice.json"),
    ("binance", "https://api4.binance.com/api/v3/ticker/price?symbol=BTCUSDT"),
    ("kraken", "https://api.kraken.com/0/public/Ticker?pair=XBTUSD"),
    ("exchangerate", "https://api.exchangerate-api.com/v4/latest/EUR"),
    ("frankfurter", "https://api.frankfurter.app/latest?from=EUR"),
    ("metals", "https://api.metals.live/v1/spot"),
    
    # WEATHER (3)
    ("openmeteo", "https://api.open-meteo.com/v1/forecast?latitude=48.85&longitude=2.35&current_weather=true"),
    ("wttr", "https://wttr.in/Paris?format=j1"),
    
    # TOURISM (8)
    ("nominatim", "https://nominatim.openstreetmap.org/search?q=Paris&format=json&limit=1"),
    ("wikivoyage", "https://en.wikivoyage.org/api/rest_v1/page/summary/Paris"),
    ("wikipedia", "https://fr.wikipedia.org/api/rest_v1/page/summary/Paris"),
    ("adresse_gouv", "https://api-adresse.data.gouv.fr/search/?q=paris&limit=1"),
    ("nager_holidays", "https://date.nager.at/api/v3/publicholidays/2024/FR"),
    
    # FOOD (5)
    ("themealdb", "https://www.themealdb.com/api/json/v1/1/search.php?s=pizza"),
    ("thecocktaildb", "https://www.thecocktaildb.com/api/json/v1/1/search.php?s=margarita"),
    ("openfoodfacts", "https://world.openfoodfacts.org/api/v0/product/737628064502.json"),
    ("openbrewerydb", "https://api.openbrewerydb.org/v1/breweries?per_page=1"),
    
    # SPORTS (3)
    ("thesportsdb", "https://www.thesportsdb.com/api/v1/json/3/searchteams.php?t=PSG"),
    
    # ENTERTAINMENT (10)
    ("deezer", "https://api.deezer.com/search?q=eminem&limit=1"),
    ("itunes", "https://itunes.apple.com/search?term=beatles&limit=1"),
    ("tvmaze", "https://api.tvmaze.com/search/shows?q=breaking"),
    ("openlibrary", "https://openlibrary.org/search.json?q=harry+potter&limit=1"),
    ("cheapshark", "https://www.cheapshark.com/api/1.0/deals?pageSize=1"),
    ("freetogame", "https://www.freetogame.com/api/games?platform=pc"),
    ("pokeapi", "https://pokeapi.co/api/v2/pokemon/pikachu"),
    
    # HEALTH (3)
    ("pubmed", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=diabetes&retmax=1&retmode=json"),
    ("openfda", "https://api.fda.gov/drug/label.json?search=aspirin&limit=1"),
    
    # TECH (6)
    ("github", "https://api.github.com/search/repositories?q=python&per_page=1"),
    ("npm", "https://registry.npmjs.org/-/v1/search?text=react&size=1"),
    ("pypi", "https://pypi.org/pypi/requests/json"),
    ("stackoverflow", "https://api.stackexchange.com/2.3/search?order=desc&sort=relevance&intitle=python&site=stackoverflow&pagesize=1"),
    ("hackernews", "https://hacker-news.firebaseio.com/v0/topstories.json"),
    
    # NEWS (4)
    ("reddit_news", "https://www.reddit.com/r/worldnews/top.json?limit=1&t=day"),
    ("devto", "https://dev.to/api/articles?per_page=1"),
    ("lobsters", "https://lobste.rs/hottest.json"),
    
    # SCIENCE (5)
    ("nasa_apod", "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY"),
    ("spacex", "https://api.spacexdata.com/v5/launches/latest"),
    ("usgs", "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_week.geojson"),
    
    # GEO (4)
    ("restcountries", "https://restcountries.com/v3.1/name/france?fields=name,capital"),
    ("datausa", "https://datausa.io/api/data?drilldowns=Nation&measures=Population"),
    
    # KNOWLEDGE (4)
    ("wikipedia_fr", "https://fr.wikipedia.org/api/rest_v1/page/summary/France"),
    ("duckduckgo", "https://api.duckduckgo.com/?q=python&format=json&no_html=1"),
    
    # GOVERNMENT (2)
    ("fbi_wanted", "https://api.fbi.gov/wanted/v1/list"),
    ("brasil", "https://brasilapi.com.br/api/feriados/v1/2024"),
    
    # JOBS (2)
    ("remoteok", "https://remoteok.com/api"),
    
    # FUN (10)
    ("quotable", "https://api.quotable.io/quotes/random"),
    ("chuck_norris", "https://api.chucknorris.io/jokes/random"),
    ("jokeapi", "https://v2.jokeapi.dev/joke/Any?safe-mode"),
    ("catfact", "https://catfact.ninja/fact"),
    ("dogapi", "https://dog.ceo/api/breeds/image/random"),
    ("bored", "https://www.boredapi.com/api/activity"),
    ("trivia", "https://opentdb.com/api.php?amount=1"),
    
    # IMAGES (5)
    ("picsum", "https://picsum.photos/v2/list?limit=1"),
    ("artic", "https://api.artic.edu/api/v1/artworks?limit=1"),
    ("met_museum", "https://collectionapi.metmuseum.org/public/collection/v1/search?q=cat"),
    ("imgflip", "https://api.imgflip.com/get_memes"),
    
    # UTILITIES (2)
    ("ipify", "https://api.ipify.org?format=json"),
]

async def test_api(name, url):
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            start = time.time()
            resp = await client.get(url, headers={"User-Agent": "WikiAsk/6.0", "Accept": "application/json"})
            elapsed = (time.time() - start) * 1000
            
            if resp.status_code == 200:
                try:
                    resp.json()
                    return {"name": name, "status": "OK", "time": round(elapsed)}
                except:
                    if not resp.text.startswith("<"):
                        return {"name": name, "status": "OK_TEXT", "time": round(elapsed)}
                    return {"name": name, "status": "HTML", "time": round(elapsed)}
            else:
                return {"name": name, "status": f"ERR_{resp.status_code}", "time": round(elapsed)}
    except httpx.TimeoutException:
        return {"name": name, "status": "TIMEOUT"}
    except Exception as e:
        return {"name": name, "status": f"ERR"}

async def main():
    print(f"Testing {len(APIS_TO_TEST)} APIs...")
    print("-" * 50)
    
    # Test in batches of 10
    results = []
    for i in range(0, len(APIS_TO_TEST), 10):
        batch = APIS_TO_TEST[i:i+10]
        tasks = [test_api(name, url) for name, url in batch]
        batch_results = await asyncio.gather(*tasks)
        results.extend(batch_results)
        
        for r in batch_results:
            status = "[OK]" if r["status"] in ["OK", "OK_TEXT"] else f"[{r['status']}]"
            time_str = f"{r.get('time', 0)}ms" if 'time' in r else ""
            print(f"{status:15} {r['name']:20} {time_str}")
    
    print("-" * 50)
    ok = len([r for r in results if r["status"] in ["OK", "OK_TEXT"]])
    timeout = len([r for r in results if r["status"] == "TIMEOUT"])
    errors = len(results) - ok - timeout
    
    print(f"OK: {ok}/{len(results)} ({round(ok/len(results)*100)}%)")
    print(f"Timeout: {timeout}")
    print(f"Errors: {errors}")
    
    if errors > 0:
        print("\nFailed APIs:")
        for r in results:
            if r["status"] not in ["OK", "OK_TEXT", "TIMEOUT"]:
                print(f"  - {r['name']}: {r['status']}")

if __name__ == "__main__":
    asyncio.run(main())
