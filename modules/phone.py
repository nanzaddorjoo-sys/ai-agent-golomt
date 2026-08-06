from modules.database import get_connection


def get_phone_statistics(phone):
    if not phone:
        return {
            "listing_count": 0,
            "district_count": 0,
            "owner_probability": 50,
        }

    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM phone_history
            WHERE phone=?
            """,
            (phone,)
        )

        listing_count = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(DISTINCT district)
            FROM phone_history
            WHERE phone=?
            """,
            (phone,)
        )

        district_count = cursor.fetchone()[0]

    if listing_count <= 1:
        probability = 95

    elif listing_count <= 3:
        probability = 80

    elif listing_count <= 5:
        probability = 60

    elif listing_count <= 10:
        probability = 35

    else:
        probability = 10

    return {
        "listing_count": listing_count,
        "district_count": district_count,
        "owner_probability": probability,
    }