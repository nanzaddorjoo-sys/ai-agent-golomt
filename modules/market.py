import sqlite3
from statistics import median


DB_PATH = "data/golomt_ai.db"


def get_market_comparison(data):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    min_area = data["area"] * 0.8
    max_area = data["area"] * 1.2

    cursor.execute(
        """
        SELECT price_per_m2
        FROM listings
        WHERE listing_type = ?
          AND district = ?
          AND khoroo = ?
          AND rooms = ?
          AND area BETWEEN ? AND ?
          AND price_per_m2 > 0
          AND link != ?
        """,
        (
            data["type"],
            data["district"],
            data["khoroo"],
            data["rooms"],
            min_area,
            max_area,
            data["link"],
        )
    )

    prices = [
        row[0]
        for row in cursor.fetchall()
        if row[0] is not None
    ]

    connection.close()

    if len(prices) < 3:
        return {
            "comparable_count": len(prices),
            "market_median": 0,
            "difference_percent": 0,
            "market_comment": "Харьцуулах зар хангалтгүй",
        }

    market_median = round(median(prices), 2)

    difference_percent = round(
        (
            data["price_per_m2"] - market_median
        )
        / market_median
        * 100,
        1
    )

    if difference_percent <= -15:
        comment = "🔥 Зах зээлээс маш хямд"
    elif difference_percent <= -7:
        comment = "✅ Зах зээлээс хямд"
    elif difference_percent <= 7:
        comment = "⚖️ Зах зээлийн дундаж"
    elif difference_percent <= 15:
        comment = "⚠️ Зах зээлээс үнэтэй"
    else:
        comment = "❌ Зах зээлээс маш үнэтэй"

    return {
        "comparable_count": len(prices),
        "market_median": market_median,
        "difference_percent": difference_percent,
        "market_comment": comment,
    }