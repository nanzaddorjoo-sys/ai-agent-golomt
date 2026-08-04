def calculate_deal_score(listing_type, price_per_m2):
    if price_per_m2 <= 0:
        return 0, "Үнэ тооцоогүй"

    if listing_type == "ОРОН СУУЦ ХУДАЛДАХ":
        if price_per_m2 <= 3:
            return 95, "🔥 Маш хямд"
        elif price_per_m2 <= 4:
            return 80, "✅ Боломжийн үнэ"
        elif price_per_m2 <= 5:
            return 60, "⚠️ Дундаж үнэ"
        else:
            return 30, "❌ Өндөр үнэ"

    if listing_type == "ОРОН СУУЦ ТҮРЭЭСЛЭХ":
        return 50, "Түрээс"

    return 0, "Тодорхойгүй"