from models import TripRequest
from planner import generate_itinerary, render_markdown

def main():
    request = TripRequest(
        destination="新加坡",
        days=2,
        preferences=["摄影", "少走回头路"],
        must_visit=["滨海湾花园"],
        avoid=[],
        transport="地铁+步行",
    )

    plans = generate_itinerary(request)
    markdown = render_markdown(request, plans)

    with open("itinerary.md", "w", encoding="utf-8") as f:
        f.write(markdown)

    print(markdown)
    print("已生成 itinerary.md")

if __name__ == "__main__":
    main()
