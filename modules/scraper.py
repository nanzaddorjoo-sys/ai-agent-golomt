from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from modules.config import MAX_PAGES


BASE_URL = "https://www.unegui.mn"


def make_absolute_url(href):
    if not href:
        return None

    if href.startswith("/"):
        return BASE_URL + href

    return href


def collect_links_from_current_page(page, category_type):
    found = []
    seen = set()

    links = page.locator("a[href*='/adv/']")

    for index in range(links.count()):
        try:
            link = links.nth(index)
            href = make_absolute_url(link.get_attribute("href"))

            if not href or href in seen:
                continue

            seen.add(href)

            try:
                title = link.inner_text().strip()
            except Exception:
                title = ""

            found.append({
                "type": category_type,
                "title": title,
                "link": href,
            })

        except Exception:
            continue

    return found


def find_next_page_link(page):
    selectors = [
        "a[rel='next']",
        "a:has-text('Дараах')",
        "a:has-text('Дараагийн')",
        ".pagination a.next",
        ".pagination-next a",
        "[class*='pagination'] a",
    ]

    for selector in selectors:
        locator = page.locator(selector)

        for index in range(locator.count()):
            try:
                link = locator.nth(index)
                href = link.get_attribute("href")
                text = link.inner_text().strip().lower()
                rel = link.get_attribute("rel")

                if not href:
                    continue

                if (
                    rel == "next"
                    or "дараа" in text
                    or "next" in text
                ):
                    return make_absolute_url(href)

            except Exception:
                continue

    return None


def open_category_page(page, url):
    for attempt in range(1, 4):
        try:
            print(f"Нээх оролдлого: {attempt}/3")

            page.goto(
                url,
                wait_until="commit",
                timeout=60000,
            )

            page.wait_for_timeout(3000)

            if page.locator("a[href*='/adv/']").count() > 0:
                return True

            print("⚠️ Зар хараахан олдсонгүй. Дахин оролдож байна.")

        except PlaywrightTimeoutError:
            print("⚠️ Хуудасны timeout гарлаа.")

            # Timeout болсон ч хуудас хэсэгчлэн ачаалсан байж болно.
            page.wait_for_timeout(3000)

            if page.locator("a[href*='/adv/']").count() > 0:
                return True

        except Exception as error:
            print(f"⚠️ Хуудас нээх алдаа: {error}")

        page.wait_for_timeout(2000)

    return False


def collect_category_pages(page, category):
    print("")
    print("=" * 65)
    print(category["type"])
    print("=" * 65)

    all_found = []
    seen_links = set()
    visited_pages = set()
    current_url = category["url"]

    for page_number in range(1, MAX_PAGES + 1):
        if current_url in visited_pages:
            print("⚠️ Өмнө уншсан хуудас дахин гарлаа.")
            break

        visited_pages.add(current_url)

        print("")
        print(f"{page_number}-р хуудас уншиж байна...")
        print(current_url)

        opened = open_category_page(page, current_url)

        if not opened:
            print("❌ Энэ хуудсыг 3 оролдлогоор нээж чадсангүй.")
            break

        page_listings = collect_links_from_current_page(
            page,
            category["type"],
        )

        new_count = 0

        for item in page_listings:
            if item["link"] in seen_links:
                continue

            seen_links.add(item["link"])
            all_found.append(item)
            new_count += 1

        print(f"✅ Энэ хуудаснаас шинэ зар: {new_count}")
        print(f"✅ Нийт цугларсан зар: {len(all_found)}")

        next_url = find_next_page_link(page)

        if not next_url:
            print("Дараагийн хуудасны линк олдсонгүй.")
            break

        current_url = next_url
        page.wait_for_timeout(1000)

    print("")
    print(
        f"{category['type']} ангиллаас нийт "
        f"{len(all_found)} зар цуглууллаа."
    )

    return all_found