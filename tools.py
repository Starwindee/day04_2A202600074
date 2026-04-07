from typing_extensions import TypedDict
from langchain_core.tools import tool

# ============================================================
# MOCK DATA – Dữ liệu giả lập hệ thống du lịch
# Lưu ý: Giá cả có logic (VD: cuối tuần đắt hơn, hạng cao hơn đắt hơn)
# ============================================================

RouteKey = tuple[str, str]
FlightRecord = TypedDict(
    "FlightRecord",
    {
        "airline": str,
        "departure": str,
        "arrival": str,
        "price": int,
        "class": str,
    },
)


class HotelRecord(TypedDict):
    name: str
    stars: int
    price_per_night: int
    area: str
    rating: float


FLIGHTS_DB: dict[RouteKey, list[FlightRecord]] = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950_000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650_000, "class": "economy"},
    ],
}

HOTELS_DB: dict[str, list[HotelRecord]] = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê", "rating": 4.5},
        {"name": "Sala Danang Beach", "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê", "rating": 4.3},
        {"name": "Fivitel Danang", "stars": 3, "price_per_night": 650_000, "area": "Sơn Trà", "rating": 4.1},
        {"name": "Memory Hostel", "stars": 2, "price_per_night": 250_000, "area": "Hải Châu", "rating": 4.6},
        {"name": "Christina's Homestay", "stars": 2, "price_per_night": 350_000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài", "rating": 4.4},
        {"name": "Sol by Meliá", "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort", "stars": 3, "price_per_night": 800_000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel", "stars": 2, "price_per_night": 200_000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central", "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel", "stars": 3, "price_per_night": 550_000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room", "stars": 2, "price_per_night": 180_000, "area": "Quận 1", "rating": 4.6},
    ]
}


def format_vnd(amount: int | float) -> str:
    """Định dạng tiền VNĐ với dấu chấm phân cách."""
    return f"{int(amount):,}".replace(",", ".") + "đ"


def normalize_city_name(city: str) -> str:
    """Chuẩn hóa tên thành phố để lookup ổn định hơn."""
    city = city.strip()
    alias_map: dict[str, str] = {
        "ha noi": "Hà Nội",
        "hà nội": "Hà Nội",
        "da nang": "Đà Nẵng",
        "đà nẵng": "Đà Nẵng",
        "phu quoc": "Phú Quốc",
        "phú quốc": "Phú Quốc",
        "ho chi minh": "Hồ Chí Minh",
        "hồ chí minh": "Hồ Chí Minh",
        "sai gon": "Hồ Chí Minh",
        "sài gòn": "Hồ Chí Minh",
        "tp hcm": "Hồ Chí Minh",
        "tphcm": "Hồ Chí Minh",
        "tp. hcm": "Hồ Chí Minh",
    }
    return alias_map.get(city.lower(), city)


def prettify_expense_name(name: str) -> str:
    """Đổi tên khoản chi cho dễ đọc."""
    cleaned = name.strip().replace("_", " ").replace("-", " ")
    mapping: dict[str, str] = {
        "ve may bay": "Vé máy bay",
        "vé máy bay": "Vé máy bay",
        "khach san": "Khách sạn",
        "khách sạn": "Khách sạn",
        "hotel": "Khách sạn",
        "may bay": "Máy bay",
        "flight": "Vé máy bay",
        "taxi": "Taxi",
        "an uong": "Ăn uống",
        "ăn uống": "Ăn uống",
        "di chuyen": "Di chuyển",
    }
    return mapping.get(cleaned.lower(), cleaned.title())


def parse_money_to_int(value: str) -> int:
    """
    Parse chuỗi tiền về số nguyên.
    Hỗ trợ: 890000, 890.000, 890,000, 890000đ, 1_200_000
    """
    raw: str = value.strip().lower()
    raw = raw.replace("vnđ", "").replace("vnd", "").replace("đ", "")
    raw = raw.replace("_", "").replace(".", "").replace(",", "").replace(" ", "")

    if not raw:
        raise ValueError("Thiếu số tiền.")

    if not raw.isdigit():
        raise ValueError(f"Không thể đọc số tiền từ '{value}'.")

    return int(raw)


@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.
    Tham số:
    - origin: thành phố khởi hành (VD: 'Hà Nội', 'Hồ Chí Minh')
    - destination: thành phố đến (VD: 'Đà Nẵng', 'Phú Quốc')
    Trả về danh sách chuyến bay với hãng, giờ bay, giá vé.
    Nếu không tìm thấy tuyến bay, trả về thông báo không có chuyến.
    """
    print(f"[search_flights] Raw input: origin={origin}, destination={destination}")
    origin = normalize_city_name(origin)
    destination = normalize_city_name(destination)
    print(f"[search_flights] Normalized route: {origin} -> {destination}")

    if origin == destination:
        return "Điểm đi và điểm đến đang trùng nhau. Vui lòng chọn hai thành phố khác nhau."

    direct_key: RouteKey = (origin, destination)
    reverse_key: RouteKey = (destination, origin)

    flights: list[FlightRecord] | None = FLIGHTS_DB.get(direct_key)
    reversed_lookup: bool = False

    if flights is None:
        flights = FLIGHTS_DB.get(reverse_key)
        reversed_lookup = flights is not None
        if reversed_lookup:
            print("[search_flights] Direct route missing, using reverse-route data for reference.")

    if not flights:
        print("[search_flights] No flight data found.")
        return f"Không tìm thấy chuyến bay từ {origin} đến {destination}."

    # Sắp xếp để agent dễ chọn chuyến rẻ trước cho budget
    sorted_flights: list[FlightRecord] = sorted(
        flights,
        key=lambda x: (x["price"], x["departure"]),
    )
    print(f"[search_flights] Found {len(sorted_flights)} flight option(s).")

    lines: list[str] = []
    title: str = f"Danh sách chuyến bay từ {origin} đến {destination}:"
    if reversed_lookup:
        title += (
            f"\nLưu ý: hệ thống không có tuyến đúng chiều, "
            f"nhưng tìm thấy dữ liệu tuyến ngược từ {destination} đến {origin} để tham khảo."
        )

    for idx, flight in enumerate(sorted_flights, start=1):
        seat_class = "Phổ thông" if flight["class"] == "economy" else "Thương gia"
        lines.append(
            f"{idx}. {flight['airline']} | {flight['departure']} - {flight['arrival']} | "
            f"{seat_class} | {format_vnd(flight['price'])}"
        )

    cheapest: FlightRecord = sorted_flights[0]
    print(
        "[search_flights] Cheapest option selected for summary: "
        f"{cheapest['airline']} at {cheapest['departure']} for {format_vnd(cheapest['price'])}."
    )
    lines.append(
        f"\nGợi ý tiết kiệm nhất: {cheapest['airline']} lúc {cheapest['departure']} "
        f"giá {format_vnd(cheapest['price'])}."
    )
    lines.append(
        "Bạn có thể dùng giá chuyến bay này làm khoản 'vé_máy_bay' khi tính ngân sách."
    )

    return title + "\n" + "\n".join(lines)


@tool
def search_hotels(city: str, max_price_per_night: int = 99999999) -> str:
    """
    Tìm kiếm khách sạn tại một thành phố, có thể lọc theo giá tối đa mỗi đêm.
    Tham số:
    - city: tên thành phố (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - max_price_per_night: giá tối đa mỗi đêm (VNĐ), mặc định không giới hạn
    Trả về danh sách khách sạn phù hợp với tên, số sao, giá, khu vực, rating.
    """
    print(f"[search_hotels] Raw input: city={city}, max_price_per_night={max_price_per_night}")
    city = normalize_city_name(city)
    print(f"[search_hotels] Normalized city: {city}")

    if city not in HOTELS_DB:
        print("[search_hotels] No hotel data found for this city.")
        return f"Hiện chưa có dữ liệu khách sạn cho thành phố {city}."

    if max_price_per_night <= 0:
        print("[search_hotels] Invalid nightly budget.")
        return "Ngân sách khách sạn mỗi đêm phải lớn hơn 0."

    hotels: list[HotelRecord] = HOTELS_DB[city]

    filtered_hotels: list[HotelRecord] = [
        hotel for hotel in hotels
        if hotel["price_per_night"] <= max_price_per_night
    ]
    print(f"[search_hotels] Filtered down to {len(filtered_hotels)} hotel option(s).")

    if not filtered_hotels:
        print("[search_hotels] No hotel matched the nightly budget.")
        return (
            f"Không tìm thấy khách sạn tại {city} với giá dưới "
            f"{format_vnd(max_price_per_night)}/đêm. Hãy thử tăng ngân sách."
        )

    # Ưu tiên rating cao, nếu bằng nhau thì rẻ hơn đứng trước
    sorted_hotels: list[HotelRecord] = sorted(
        filtered_hotels,
        key=lambda h: (-h["rating"], h["price_per_night"], -h["stars"])
    )

    lines: list[str] = [f"Khách sạn phù hợp tại {city} (tối đa {format_vnd(max_price_per_night)}/đêm):"]
    for idx, hotel in enumerate(sorted_hotels, start=1):
        lines.append(
            f"{idx}. {hotel['name']} | {hotel['stars']} sao | "
            f"{hotel['area']} | Rating {hotel['rating']}/5 | "
            f"{format_vnd(hotel['price_per_night'])}/đêm"
        )

    best_value: HotelRecord = sorted_hotels[0]
    cheapest: HotelRecord = min(sorted_hotels, key=lambda h: h["price_per_night"])
    print(
        "[search_hotels] Best overall option: "
        f"{best_value['name']} at {format_vnd(best_value['price_per_night'])}/night."
    )
    print(
        "[search_hotels] Cheapest option: "
        f"{cheapest['name']} at {format_vnd(cheapest['price_per_night'])}/night."
    )

    lines.append(
        f"\nGợi ý nổi bật: {best_value['name']} (rating {best_value['rating']}/5, "
        f"{format_vnd(best_value['price_per_night'])}/đêm)."
    )
    lines.append(
        f"Lựa chọn rẻ nhất: {cheapest['name']} với giá "
        f"{format_vnd(cheapest['price_per_night'])}/đêm."
    )
    lines.append(
        "Bạn có thể dùng giá/đêm này làm khoản 'khách_sạn' khi tính ngân sách "
        "(nếu ở nhiều đêm thì nhân với số đêm)."
    )

    return "\n".join(lines)


@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại sau khi trừ các khoản chi phí.
    Tham số:
    - total_budget: tổng ngân sách ban đầu (VNĐ)
    - expenses: chuỗi mô tả các khoản chi, mỗi khoản cách nhau bởi dấu phẩy, định dạng
      'tên_khoản:số_tiền' (VD: 'vé_máy_bay:890000,khách_sạn:650000')
    Trả về bảng chi tiết các khoản chi và số tiền còn lại.
    Nếu vượt ngân sách, cảnh báo rõ ràng số tiền thiếu.
    """
    print(f"[calculate_budget] Total budget received: {format_vnd(total_budget)}")
    print(f"[calculate_budget] Raw expenses input: {expenses}")

    if total_budget <= 0:
        print("[calculate_budget] Invalid total budget.")
        return "Ngân sách tổng phải lớn hơn 0."

    if not expenses or not expenses.strip():
        print("[calculate_budget] Missing expenses input.")
        return "Lỗi định dạng expenses: bạn chưa cung cấp khoản chi nào."

    parsed_expenses: list[tuple[str, int]] = []
    errors: list[str] = []

    items: list[str] = [item.strip() for item in expenses.split(",") if item.strip()]
    if not items:
        print("[calculate_budget] Could not parse any expense item.")
        return "Lỗi định dạng expenses: không đọc được danh sách khoản chi."

    for idx, item in enumerate(items, start=1):
        if ":" not in item:
            errors.append(
                f"Mục {idx} '{item}' không đúng định dạng 'tên_khoản:số_tiền'."
            )
            continue

        name_part, amount_part = item.split(":", 1)
        name = name_part.strip()
        amount_raw = amount_part.strip()

        if not name:
            errors.append(f"Mục {idx} '{item}' bị thiếu tên khoản chi.")
            continue

        try:
            amount: int = parse_money_to_int(amount_raw)
            parsed_expenses.append((name, amount))
            print(f"[calculate_budget] Parsed expense: {name}={format_vnd(amount)}")
        except ValueError as exc:
            errors.append(f"Mục {idx} '{item}' lỗi số tiền: {exc}")

    if errors:
        print(f"[calculate_budget] Found {len(errors)} invalid expense item(s).")
        return (
            "Lỗi định dạng expenses:\n- "
            + "\n- ".join(errors)
            + "\nVí dụ hợp lệ: 'vé_máy_bay:890000,khách_sạn:650000,ăn_uống:300000'"
        )

    total_expense: int = sum(amount for _, amount in parsed_expenses)
    remaining: int = total_budget - total_expense
    print(f"[calculate_budget] Total expense: {format_vnd(total_expense)}")
    print(f"[calculate_budget] Remaining budget: {format_vnd(remaining)}")

    lines: list[str] = ["Bảng chi phí:"]
    for name, amount in parsed_expenses:
        lines.append(f"- {prettify_expense_name(name)}: {format_vnd(amount)}")

    lines.append("---")
    lines.append(f"Tổng chi: {format_vnd(total_expense)}")
    lines.append(f"Ngân sách: {format_vnd(total_budget)}")

    if remaining >= 0:
        print("[calculate_budget] Budget is within the planned limit.")
        lines.append(f"Còn lại: {format_vnd(remaining)}")

        # Gợi ý logic liên kết với search_hotels
        if remaining > 0:
            lines.append(
                f"Gợi ý: bạn có thể dùng khoảng {format_vnd(remaining)} còn lại "
                "để chọn khách sạn phù hợp hoặc bổ sung chi phí ăn uống/di chuyển."
            )
    else:
        deficit: int = abs(remaining)
        print(f"[calculate_budget] Budget exceeded by {format_vnd(deficit)}.")
        lines.append(f"Vượt ngân sách: {format_vnd(deficit)}")
        lines.append(
            "Cần điều chỉnh: hãy chọn chuyến bay rẻ hơn, giảm số đêm ở, "
            "hoặc tìm khách sạn có giá thấp hơn."
        )

    return "\n".join(lines)
