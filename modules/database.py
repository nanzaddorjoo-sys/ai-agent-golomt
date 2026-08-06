import os
import sqlite3


DB_PATH = "data/golomt_ai.db"


def get_connection():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_database():
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link TEXT UNIQUE,
                listing_type TEXT,
                title TEXT,
                price TEXT,
                district TEXT,
                khoroo INTEGER,
                rooms INTEGER,
                current_floor INTEGER,
                building_floors INTEGER,
                build_year INTEGER,
                area REAL,
                price_per_m2 REAL,
                phone TEXT,
                owner_score INTEGER,
                deal_score INTEGER,
                ai_comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS phone_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT NOT NULL,
                listing_link TEXT NOT NULL,
                district TEXT,
                khoroo INTEGER,
                title TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(phone, listing_link)
            )
            """
        )

        connection.commit()


def save_listing_to_database(data):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO listings (
                link,
                listing_type,
                title,
                price,
                district,
                khoroo,
                rooms,
                current_floor,
                building_floors,
                build_year,
                area,
                price_per_m2,
                phone,
                owner_score,
                deal_score,
                ai_comment
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(link) DO UPDATE SET
                listing_type = excluded.listing_type,
                title = excluded.title,
                price = excluded.price,
                district = excluded.district,
                khoroo = excluded.khoroo,
                rooms = excluded.rooms,
                current_floor = excluded.current_floor,
                building_floors = excluded.building_floors,
                build_year = excluded.build_year,
                area = excluded.area,
                price_per_m2 = excluded.price_per_m2,
                phone = excluded.phone,
                owner_score = excluded.owner_score,
                deal_score = excluded.deal_score,
                ai_comment = excluded.ai_comment,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                data["link"],
                data.get("type", ""),
                data["title"],
                data["price"],
                data["district"],
                data["khoroo"],
                data["rooms"],
                data["current_floor"],
                data["building_floors"],
                data["build_year"],
                data["area"],
                data["price_per_m2"],
                data["phone"],
                data["owner_score"],
                data["deal_score"],
                data["ai_comment"],
            )
        )

        phone = data.get("phone", "").strip()

        if phone:
            cursor.execute(
                """
                INSERT INTO phone_history (
                    phone,
                    listing_link,
                    district,
                    khoroo,
                    title
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(phone, listing_link) DO UPDATE SET
                    district = excluded.district,
                    khoroo = excluded.khoroo,
                    title = excluded.title,
                    last_seen = CURRENT_TIMESTAMP
                """,
                (
                    phone,
                    data["link"],
                    data["district"],
                    data["khoroo"],
                    data["title"],
                )
            )

        connection.commit()


def listing_exists(link):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT 1
            FROM listings
            WHERE link = ?
            LIMIT 1
            """,
            (link,)
        )

        return cursor.fetchone() is not None


if __name__ == "__main__":
    create_database()