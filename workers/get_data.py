import requests
from datetime import datetime, timezone

TSETMC_URL = "https://cdn.tsetmc.com/api/ClosingPrice/GetMarketWatch"

TARGET_SYMBOLS = {
    "شپنا",
    "فملي",
    "وبملت",
    "فولاد",
    "شتران",
    "كگل",
    "تاپيكو",
    "شستا",
    "وتجارت",
    "فارس",
}

def fetch_market_data():
    response = requests.get(
        TSETMC_URL,
        params={"withBestLimits": "true"},
        timeout=10
    )

    response.raise_for_status()

    records = response.json()["marketwatch"]

    selected = []

    for record in records:
        symbol = record["lva"].strip()

        if symbol not in TARGET_SYMBOLS:
            continue
        
        order_book = record.get("blDs", [])

        selected.append({
            "symbol": symbol,
            "instrument_id": record["insID"],
            "last_price": record["pcl"],
            "closing_price": record["pClosing"],
            "order_book": order_book,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

    return selected
