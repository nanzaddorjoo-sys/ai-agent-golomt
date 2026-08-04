import os

from openpyxl import Workbook, load_workbook


EXCEL_PATH = "output/unegui_data.xlsx"


def create_excel():
    os.makedirs("output", exist_ok=True)

    if os.path.exists(EXCEL_PATH):
        os.remove(EXCEL_PATH)

    wb = Workbook()

    ws = wb.active
    ws.title = "Unegui Data"

    ws.append([
        "Title",
        "Price",
        "District",
        "Khoroo",
        "Rooms",
        "Current Floor",
        "Building Floors",
        "Build Year",
        "Area",
        "Price per m²",
        "Phone",
        "Owner Score",
        "Link"
    ])

    wb.save(EXCEL_PATH)

    print("=" * 60)
    print("GOLOMT AI")
    print("Excel файл амжилттай үүслээ.")
    print(EXCEL_PATH)


def save_listing(data):

    if not os.path.exists(EXCEL_PATH):
        create_excel()

    wb = load_workbook(EXCEL_PATH)
    ws = wb.active

    ws.append([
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
        data["link"]
    ])

    wb.save(EXCEL_PATH)

    print("✅ Excel-д нэг мөр нэмлээ.")


if __name__ == "__main__":
    create_excel()