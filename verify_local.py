import requests
import sys

# Test LOCAL first
BASE_URL = "http://localhost:8001"

print(f"🔍 Verifying LOCAL Server: {BASE_URL}")

def test(url):
    print(f"Testing {url}...", end=" ")
    try:
        resp = requests.get(url)
        print(f"{resp.status_code}")
        if resp.status_code != 200:
            print(resp.text[:300])
    except Exception as e:
        print(f"ERROR: {e}")

test(f"{BASE_URL}/api/health")
test(f"{BASE_URL}/api/v6/search?q=test")
