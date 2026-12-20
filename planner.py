import json
import os

from google import genai

from models import TripRequest, DayPlan, Place

def generate_itinerary(request: TripRequest) -> list[DayPlan]:
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError("没有读到 GEMINI_API_KEY")

    client = genai.Client()

    prompt = f"""
你是一个旅行规划师。根据下面要求生成行程，只输出 JSON，不要输出解释文字，不要用 markdown 代码块。

目的地：{request.destination}
天数：{request.days}
偏好：{", ".join(request.preferences)}
必须去：{", ".join(request.must_visit) or "无"}
绝对不去：{", ".join(request.avoid) or "无"}
交通方式：{request.transport}

要求：
1. 恰好 {request.days} 天，每天 3 到 4 个地点
2. 同一天地点按地理位置顺路排，不要来回折返
3. 地点名称必须准确，不要改名，不要编造不存在的地点
4. 绝对不去的地点一个都不能出现
5. highlight 写这个地点最值得看的一点，摄影相关优先
6. note 写实用提醒，没有就写空字符串

JSON 格式严格如下：
{{
  "days": [
    {{
      "day": 1,
      "title": "当天主题",
      "places": [
        {{"name": "地点名", "time": "09:00", "highlight": "亮点", "note": "备注"}}
      ]
    }}
  ]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    data = json.loads(response.text)

    plans = []
    for day_data in data["days"]:
        places = [
            Place(
                name=p["name"],
                time=p["time"],
                highlight=p["highlight"],
                note=p.get("note", ""),
            )
            for p in day_data["places"]
        ]
        plans.append(DayPlan(day=day_data["day"], title=day_data["title"], places=places))

    return plans

def render_markdown(request: TripRequest, plans: list[DayPlan]) -> str:
    lines = [f"# {request.destination} {request.days}天行程", ""]
    lines.append(f"- 偏好：{', '.join(request.preferences)}")
    lines.append(f"- 交通：{request.transport}")
    lines.append("")

    for plan in plans:
        lines.append(f"## Day {plan.day}：{plan.title}")
        for place in plan.places:
            lines.append(f"- **{place.time} {place.name}**：{place.highlight}")
            if place.note:
                lines.append(f"  - 备注：{place.note}")
        lines.append("")

    return "\n".join(lines)