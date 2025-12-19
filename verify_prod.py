import requests
import sys

BASE_URL = "https://universal-api-hub.fly.dev"

def test_endpoint(name, url):
    print(f"Testing {name} ({url})...", end=" ")
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print("✅ OK")
            return True, response.json()
        else:
            print(f"❌ FAILED ({response.status_code})")
            print(response.text[:200])
            return False, None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False, None

print(f"🔍 Verifying Production Server: {BASE_URL}")

# 1. Health
ok, _ = test_endpoint("Health", f"{BASE_URL}/api/health")
if not ok: sys.exit(1)

# 2. Trending (Tech)
ok, data = test_endpoint("Trending Tech", f"{BASE_URL}/api/trending/tech?limit=2")
if not ok or not data.get("success"):
    print("  -> Trending Tech failed")

# 3. Trending (Lifestyle)
ok, data = test_endpoint("Trending Lifestyle", f"{BASE_URL}/api/trending?category=lifestyle&limit=2")
if not ok or not data.get("success"):
    print("  -> Trending Lifestyle failed")

# 4. Search
ok, data = test_endpoint("Search", f"{BASE_URL}/api/v6/search?q=test")
if not ok:
    print("  -> Search failed")

print("\n✅ Verification Complete.")
