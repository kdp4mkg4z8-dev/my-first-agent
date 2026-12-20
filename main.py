from datetime import date

from models import TripRequest
from planner import generate_itinerary, render_markdown
from tools import get_weather


def ask_list(prompt: str) -> list[str]:
    text = input(prompt).strip()
    if not text:
        return []
    for sep in ["，", "、"]:
        text = text.replace(sep, ",")
    return [item.strip() for item in text.split(",") if item.strip()]


def main():
    print("=== 旅行规划 Agent ===")
    print("直接回车 = 用默认值\n")

    destination = input("目的地（默认：新加坡）：").strip() or "新加坡"

    days_text = input("天数（默认：2）：").strip() or "2"
    try:
        days = int(days_text)
    except ValueError:
        print("天数要填数字，比如 3")
        return

    start_date = input("出发日期 YYYY-MM-DD（默认：今天）：").strip()
    if start_date:
        try:
            date.fromisoformat(start_date)
        except ValueError:
            print("日期格式不对，要像这样：2026-12-25")
            return

    preferences = ask_list("偏好，用逗号分隔（默认：摄影,少走回头路）：") or ["摄影", "少走回头路"]
    must_visit = ask_list("必须去的地点，用逗号分隔（没有就回车）：")
    avoid = ask_list("绝对不去的地点，用逗号分隔（没有就回车）：")
    transport = input("交通方式（默认：地铁+步行）：").strip() or "地铁+步行"

    request = TripRequest(
        destination=destination,
        days=days,
        preferences=preferences,
        must_visit=must_visit,
        avoid=avoid,
        transport=transport,
        start_date=start_date,
    )

    weather = get_weather(destination, days, start_date)
    if weather:
        print("\n天气：")
        for line in weather:
            print(f"  {line}")

    print(f"\n正在规划 {destination} {days} 天行程，请稍等...\n")

    plans = generate_itinerary(request, weather)
    markdown = render_markdown(request, plans, weather)

    with open("itinerary.md", "w", encoding="utf-8") as f:
        f.write(markdown)

    print(markdown)
    print("已生成 itinerary.md")


if __name__ == "__main__":
    main()
