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
    if author_ad_count <= 1:
        return 95

    if author_ad_count <= 3:
        return 80

    if author_ad_count <= 5:
        return 65

    if author_ad_count <= 10:
        return 40

    return 15