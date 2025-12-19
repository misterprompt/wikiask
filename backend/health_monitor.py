"""
🛡️ HEALTH MONITOR - Keep-Alive Service
========================================
This script pings the backend health endpoint every 5 minutes
to prevent Fly.io from suspending the machine due to inactivity.

Can be run as a cron job or background service.
"""

import asyncio
import httpx
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HEALTH_URL = "https://universal-api-hub.fly.dev/api/health"
PING_INTERVAL = 300  # 5 minutes


async def ping_health():
    """Ping the health endpoint to keep the server alive."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        while True:
            try:
                start = datetime.now()
                resp = await client.get(HEALTH_URL)
                elapsed = (datetime.now() - start).total_seconds()
                
                if resp.status_code == 200:
                    data = resp.json()
                    logger.info(f"✅ [{datetime.now().strftime('%H:%M:%S')}] Health OK - {elapsed:.2f}s - Status: {data.get('status', 'unknown')}")
                else:
                    logger.warning(f"⚠️ [{datetime.now().strftime('%H:%M:%S')}] Health returned {resp.status_code}")
                    
            except httpx.TimeoutException:
                logger.error(f"❌ [{datetime.now().strftime('%H:%M:%S')}] Health timeout!")
            except Exception as e:
                logger.error(f"❌ [{datetime.now().strftime('%H:%M:%S')}] Health error: {e}")
            
            await asyncio.sleep(PING_INTERVAL)


if __name__ == "__main__":
    logger.info(f"🚀 Starting health monitor - pinging every {PING_INTERVAL}s")
    logger.info(f"📍 Target: {HEALTH_URL}")
    asyncio.run(ping_health())
