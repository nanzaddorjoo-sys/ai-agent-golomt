import re

from modules.analyzer import calculate_deal_score
from modules.market import get_market_comparison
from modules.owner import (
    get_author_link,
    count_author_ads,
    calculate_owner_score,
)


def get_first_text(page, selectors):
    for selector in selectors:
        locator = page.locator(selector)

        if locator.count() == 0:
            continue

        try:
            text = locator.first.inner_text().strip()

            if text:
                return text
        except Exception:
            continue

    return ""


def get_area(title):
    if not title:
        return 0

    match = re.search(
        r"(\d+(?:[.,]\d+)?)\s*(?:мкв|м²|м2)",
        title.lower()
    )

    if match:
        try:
            return float(
                match.group(1).replace(",", ".")
            )
        except ValueError:
            return 0

    return 0


def get_price_million(price):
    if not price:
        return 0

    text = (
        price.lower()
        .replace("₮", "")
        .replace(",", ".")
        .strip()
    )

    match = re.search(
        r"(\d+(?:\.\d+)?)",
        text
    )

    if not match:
        return 0

    try:
        value = float(match.group(1))
    except ValueError:
        return 0

    if "тэрбум" in text:
        return value * 1000

    if "сая" in text:
        return value

    return value


def calculate_price_per_m2(price, area):
    if area <= 0:
        return 0

    price_million = get_price_million(price)

    if price_million <= 0:
        return 0

    return round(
        price_million / area,
        2
    )


def get_district(body_text):
    match = re.search(
        r"Байршил:\s*Улаанбаатар\s*—\s*([^—\n]+)",
        body_text
    )

    if match:
        return match.group(1).strip()

    return ""


def get_khoroo(body_text):
    match = re.search(
        r"Байршил:.*?—\s*(\d+)-р хороо",
        body_text
    )

    if match:
        return int(match.group(1))

    return 0


def get_build_year(body_text):
    match = re.search(
        r"Ашиглалтанд орсон он:\s*(\d{4})",
        body_text
    )

    if match:
        return int(match.group(1))

    return 0


def get_building_floors(body_text):
    match = re.search(
        r"Барилгын давхар:\s*(\d+)",
        body_text
    )

    if match:
        return int(match.group(1))

    return 0


def get_current_floor(body_text):
    match = re.search(
        r"Хэдэн давхарт:\s*(\d+)",
        body_text
    )

    if match:
        return int(match.group(1))

    return 0


def get_rooms(title):
    if not title:
        return 0

    match = re.search(
        r"(\d+)\s*өрөө",
        title.lower()
    )

    if match:
        return int(match.group(1))

    return 0


def read_first_listing(page, listing):
    page.goto(
        listing["link"],
        wait_until="domcontentloaded",
        timeout=60000
    )

    page.wait_for_timeout(1500)

    body_text = page.locator("body").inner_text()

    title = get_first_text(
        page,
        [
            "h1",
            ".title-announcement",
            ".announcement__title"
        ]
    )

    price = get_first_text(
        page,
        [
            ".announcement-price__cost",
            ".announcement-price",
            ".price-meta",
            "[class*='price']"
        ]
    )

    phone = get_first_text(
        page,
        [
            "a[href^='tel:']",
            "[class*='phone']",
            "[class*='number']"
        ]
    )

    author_name = get_first_text(
        page,
        [
            ".announcement-author__name",
            ".author-name",
            "[class*='author']"
        ]
    )

    area = get_area(title)

    price_per_m2 = calculate_price_per_m2(
        price,
        area
    )

    district = get_district(body_text)
    khoroo = get_khoroo(body_text)
    rooms = get_rooms(title)
    build_year = get_build_year(body_text)
    current_floor = get_current_floor(body_text)
    building_floors = get_building_floors(body_text)

    deal_score, ai_comment = calculate_deal_score(
        listing["type"],
        price_per_m2
    )

    market_data = get_market_comparison({
        "type": listing["type"],
        "district": district,
        "khoroo": khoroo,
        "rooms": rooms,
        "area": area,
        "price_per_m2": price_per_m2,
        "link": listing["link"],
    })

    author_link = get_author_link(page)

    author_ad_count = count_author_ads(
        page,
        author_link
    )

    owner_score = calculate_owner_score(
        author_ad_count
    )

    print("=" * 60)
    print(f"✅ Төрөл: {listing['type']}")
    print(f"✅ Гарчиг: {title}")
    print(f"✅ Үнэ: {price}")
    print(f"✅ Дүүрэг: {district}")
    print(f"✅ Хороо: {khoroo}")
    print(f"✅ Өрөө: {rooms}")
    print(
        f"✅ Давхар: "
        f"{current_floor}/{building_floors}"
    )
    print(
        f"✅ Ашиглалтад орсон он: "
        f"{build_year}"
    )
    print(f"✅ Талбай: {area} м²")
    print(
        f"✅ 1м² үнэ: "
        f"{price_per_m2} сая ₮"
    )
    print(f"✅ Утас: {phone}")
    print(f"✅ Эзэмшигч: {author_name}")
    print(f"✅ Эзэмшигчийн хуудас: {author_link}")
    print(f"✅ Нийт зар: {author_ad_count}")
    print(f"✅ Owner Score: {owner_score}")
    print(f"✅ Deal Score: {deal_score}")
    print(f"✅ AI Comment: {ai_comment}")

    print(
        f"✅ Харьцуулсан зар: "
        f"{market_data['comparable_count']}"
    )
    print(
        f"✅ Зах зээлийн медиан: "
        f"{market_data['market_median']} сая ₮/м²"
    )
    print(
        f"✅ Зах зээлийн зөрүү: "
        f"{market_data['difference_percent']}%"
    )
    print(
        f"✅ Market Comment: "
        f"{market_data['market_comment']}"
    )
    print(f"✅ Зарын линк: {listing['link']}")

    return {
        "type": listing["type"],
        "title": title,
        "price": price,
        "district": district,
        "khoroo": khoroo,
        "rooms": rooms,
        "current_floor": current_floor,
        "building_floors": building_floors,
        "build_year": build_year,
        "area": area,
        "price_per_m2": price_per_m2,
        "phone": phone,
        "owner_score": owner_score,
        "deal_score": deal_score,
        "ai_comment": ai_comment,
        "comparable_count": market_data[
            "comparable_count"
        ],
        "market_median": market_data[
            "market_median"
        ],
        "difference_percent": market_data[
            "difference_percent"
        ],
        "market_comment": market_data[
            "market_comment"
        ],
        "link": listing["link"],
    }