from playwright.sync_api import sync_playwright

from modules.database import (
    create_database,
    save_listing_to_database,
    listing_exists,
)
from modules.config import CATEGORIES, TEST_LIMIT
from modules.scraper import collect_category_pages
from modules.parser import read_first_listing
from modules.excel import save_listing


def create_fresh_page(context, old_page=None):
    if old_page is not None:
        try:
            if not old_page.is_closed():
                old_page.close(timeout=5000)
        except Exception:
            pass

    page = context.new_page()

    try:
        page.goto(
            "about:blank",
            wait_until="commit",
            timeout=10000
        )
    except Exception:
        pass

    return page


def run_agent():
    create_database()

    with sync_playwright() as playwright:
        browser = playwright.chromium.connect_over_cdp(
            "http://127.0.0.1:9222"
        )

        if not browser.contexts:
            print("❌ Chrome-той холбогдож чадсангүй.")
            return

        context = browser.contexts[0]
        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        all_listings = []
        all_seen_links = set()

        for category in CATEGORIES:
            category_listings = collect_category_pages(
                page,
                category
            )

            for item in category_listings:
                if item["link"] in all_seen_links:
                    continue

                all_seen_links.add(item["link"])
                all_listings.append(item)

        print("")
        print("=" * 65)
        print("GOLOMT AI ТАЙЛАН")
        print("=" * 65)
        print(
            f"✅ Нийт давхардалгүй зар: "
            f"{len(all_listings)}"
        )

        sale_count = sum(
            1
            for item in all_listings
            if item["type"] == "ОРОН СУУЦ ХУДАЛДАХ"
        )

        rent_count = sum(
            1
            for item in all_listings
            if item["type"] == "ОРОН СУУЦ ТҮРЭЭСЛЭХ"
        )

        print(f"✅ Худалдах зар: {sale_count}")
        print(f"✅ Түрээслэх зар: {rent_count}")

        if not all_listings:
            print("❌ Унших зар олдсонгүй.")
            print("")
            input(
                "Дуусгахдаа Terminal дээр Enter дар: "
            )
            return

        listings_to_read = (
            all_listings
            if TEST_LIMIT is None
            else all_listings[:TEST_LIMIT]
        )

        total = len(listings_to_read)

        for number, listing in enumerate(
            listings_to_read,
            start=1
        ):
            if number > 1 and (number - 1) % 100 == 0:
                print("")
                print("♻️ Chrome page шинэчилж байна...")

                try:
                    page = create_fresh_page(
                        context,
                        page
                    )
                except Exception as error:
                    print(
                        "❌ Chrome page шинэчлэхэд "
                        "алдаа гарлаа:"
                    )
                    print(error)
                    break

            print("")
            print("=" * 70)
            print(f"{number}/{total} зар уншиж байна")
            print(f"{number / total * 100:.1f}%")
            print("=" * 70)

            if listing_exists(listing["link"]):
                print(
                    "⏩ Database-д байгаа тул "
                    "алгаслаа."
                )
                continue

            try:
                data = read_first_listing(
                    page,
                    listing
                )

                if not data:
                    print(
                        "❌ Зарын мэдээлэл "
                        "буцаагдсангүй."
                    )
                    continue

                save_listing_to_database(data)

                if data["owner_score"] >= 60:
                    save_listing(data)
                else:
                    print(
                        f"⏭ Owner Score "
                        f"{data['owner_score']} тул "
                        "Excel-д хадгалсангүй."
                    )

            except Exception as error:
                print(
                    "❌ Энэ зарыг уншихад "
                    "алдаа гарлаа:"
                )
                print(error)
                print(
                    "➡ Дараагийн зар руу "
                    "шилжиж байна."
                )

                try:
                    page = create_fresh_page(
                        context,
                        page
                    )
                except Exception as page_error:
                    print(
                        "❌ Шинэ page нээж "
                        "чадсангүй:"
                    )
                    print(page_error)
                    break

            try:
                page.wait_for_timeout(700)
            except Exception:
                try:
                    page = create_fresh_page(
                        context,
                        page
                    )
                except Exception as error:
                    print(
                        "❌ Page сэргээж "
                        "чадсангүй:"
                    )
                    print(error)
                    break

        print("")
        input(
            "Дуусгахдаа Terminal дээр Enter дар: "
        )


if __name__ == "__main__":
    run_agent()