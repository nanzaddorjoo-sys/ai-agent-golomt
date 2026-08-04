import sqlite3

DB_PATH = "data/golomt_ai.db"


def show_top_listings(limit=20):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            title,
            price,
            district,
            khoroo,
            rooms,
            area,
            price_per_m2,
            phone,
            owner_score,
            deal_score,
            ai_comment,
            link
        FROM listings
        WHERE owner_score >= 60
        ORDER BY
            deal_score DESC,
            owner_score DESC,
            price_per_m2 ASC
        LIMIT ?
        """,
        (limit,)
    )

    rows = cursor.fetchall()
    connection.close()

    print("=" * 90)
    print("🏆 GOLOMT AI - TOP OWNER LISTINGS")
    print("=" * 90)

    for i, row in enumerate(rows, start=1):
        (
            title,
            price,
            district,
            khoroo,
            rooms,
            area,
            price_per_m2,
            phone,
            owner_score,
            deal_score,
            ai_comment,
            link
        ) = row

        print(f"\n{i}. {title}")
        print(f"Үнэ           : {price}")
        print(f"Байршил       : {district} {khoroo}-р хороо")
        print(f"Өрөө          : {rooms}")
        print(f"Талбай        : {area} м²")
        print(f"1м² үнэ       : {price_per_m2} сая ₮")
        print(f"Утас          : {phone}")
        print(f"Owner Score   : {owner_score}")
        print(f"Deal Score    : {deal_score}")
        print(f"AI Comment    : {ai_comment}")
        print(f"Link          : {link}")
        print("-" * 90)


if __name__ == "__main__":
    show_top_listings(20)