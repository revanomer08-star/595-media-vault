import os
import json
import random
import requests
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
}

def fetch_google_trends_rss(geo: str = "US") -> list:
    url = f"https://google.com{geo}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(r.text)
            titles = [item.find("title").text for item in root.findall(".//item") if item.find("title") is not None]
            return titles[:10]
    except Exception:
        pass
    return []

def fetch_psychology_trends() -> list:
    topics = []
    subreddits = ["psychology", "socialskills", "manipulation", "BehavioralEconomics"]
    for sub in random.sample(subreddits, 2):
        try:
            url = f"https://reddit.com{sub}/top.json?t=day&limit=8"
            r = requests.get(url, headers={"User-Agent": "595MediaTrendBot/1.0"}, timeout=10)
            if r.status_code == 200:
                posts = r.json().get("data", {}).get("children", [])
                for p in posts:
                    d = p.get("data", {})
                    if not d.get("stickied") and d.get("score", 0) > 50:
                        topics.append(f"{d.get('title')} (Engagement: {d.get('score')} upvotes, {d.get('num_comments')} comments)")
        except Exception:
            continue
    if not topics:
        topics = [
            "Dark psychology reverse framing technique used in high-stakes negotiations",
            "Why silent eye contact triggers subconscious compliance within 4 seconds",
            "The Benjamin Franklin effect: how asking a small favor rewires trust"
        ]
    return topics[:6]

def fetch_crypto_whale_trends() -> list:
    topics = []
    try:
        r = requests.get("https://coingecko.com", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            coins = r.json().get("coins", [])[:5]
            for c in coins:
                item = c.get("item", {})
                topics.append(f"Whale accumulation alert on {item.get('name')} ({item.get('symbol')}) - Rank #{item.get('market_cap_rank')}")
    except Exception:
        pass
    try:
        r2 = requests.get("https://reddit.comCryptoCurrency/top.json?t=day&limit=6", headers={"User-Agent": "595MediaTrendBot/1.0"}, timeout=10)
        if r2.status_code == 200:
            for p in r2.json().get("data", {}).get("children", []):
                d = p.get("data", {})
                if not d.get("stickied"):
                    topics.append(d.get("title"))
    except Exception:
        pass
    if not topics:
        topics = [
            "Dormant Bitcoin whale wallet moves $140M after 11 years before market open",
            "How institutional liquidity hunts retail stop-losses in midnight sessions"
        ]
    return topics[:6]

def fetch_space_quantum_trends() -> list:
    topics = []
    try:
        r = requests.get("https://nasa.gov", timeout=10)
        if r.status_code == 200:
            items = r.json().get("collection", {}).get("items", [])[:6]
            for it in items:
                data = it.get("data", [{}])[0]
                if data.get("title"):
                    topics.append(f"NASA Discovery: {data.get('title')}")
    except Exception:
        pass
    try:
        r2 = requests.get("https://reddit.comspace/top.json?t=day&limit=6", headers={"User-Agent": "595MediaTrendBot/1.0"}, timeout=10)
        if r2.status_code == 200:
            for p in r2.json().get("data", {}).get("children", []):
                d = p.get("data", {})
                if not d.get("stickied"):
                    topics.append(d.get("title"))
    except Exception:
        pass
    if not topics:
        topics = [
            "James Webb detects unexplained structure near event horizon of supermassive black hole",
            "The Boötes Void: why 330 million light-years of space is completely empty"
        ]
    return topics[:6]

def get_viral_brief(brand: str) -> dict:
    us_trends = fetch_google_trends_rss("US")
    uk_trends = fetch_google_trends_rss("GB")
    if brand == "subconscious_matrix":
        niche_trends = fetch_psychology_trends()
    elif brand == "whale_wallet_tracker":
        niche_trends = fetch_crypto_whale_trends()
    elif brand == "the_quantum_archive":
        niche_trends = fetch_space_quantum_trends()
    else:
        raise ValueError(f"Bilinmeyen marka: {brand}")

    selected_topic = random.choice(niche_trends)
    return {
        "brand": brand,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "selected_viral_topic": selected_topic,
        "all_niche_signals": niche_trends,
        "uk_us_macro_trends": (us_trends[:3] + uk_trends[:3])
    }

if __name__ == "__main__":
    for b in ["subconscious_matrix", "whale_wallet_tracker", "the_quantum_archive"]:
        res = get_viral_brief(b)
        print(f"\n🔥 [{b.upper()}] Seçilen Canlı Trend: {res['selected_viral_topic']}")
