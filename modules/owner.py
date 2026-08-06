import re


def make_absolute_url(href):
    if not href:
        return None

    if href.startswith("/"):
        return "https://www.unegui.mn" + href

    return href


def get_author_link(page):
    for link in page.locator("a").all():
        try:
            href = link.get_attribute("href")

            if href and "/items/author/" in href:
                return make_absolute_url(href)

        except Exception:
            continue

    return None


def count_author_ads(page, author_link):
    if not author_link:
        return 0

    try:
        page.goto(
            author_link,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(1500)

        body_text = page.locator("body").inner_text()

        match = re.search(
            r"Олдлоо\s+(\d+)\s+зар",
            body_text
        )

        if match:
            return int(match.group(1))

    except Exception as error:
        print("❌ Эзэмшигчийн зарын тоо уншихад алдаа:")
        print(error)
        return 0

    return 0


def calculate_owner_score(author_ad_count):
    if author_ad_count == 0:
        return 50

    if author_ad_count == 1:
        return 100

    if author_ad_count == 2:
        return 95

    if author_ad_count == 3:
        return 90

    if author_ad_count <= 5:
        return 80

    if author_ad_count <= 8:
        return 65

    if author_ad_count <= 12:
        return 45

    if author_ad_count <= 20:
        return 25

    return 10
def get_name_penalty(author_name):
    if not author_name:
        return 0

    text = author_name.lower()

    agent_words = [
        "remax",
        "century",
        "property",
        "properties",
        "real estate",
        "broker",
        "agent",
        "агент",
        "зууч",
        "үл хөдлөх",
        "компани",
        "agency",
    ]

    for word in agent_words:
        if word in text:
            return 30

    return 0
def get_description_penalty(description):
    if not description:
        return 0

    text = description.lower()

    agent_words = [
        "зууч",
        "broker",
        "агент",
        "remax",
        "century",
        "property",
        "үл хөдлөх",
        "commission",
        "комисс",
        "agency",
        "real estate",
    ]

    for word in agent_words:
        if word in text:
            return 25

    return 0
