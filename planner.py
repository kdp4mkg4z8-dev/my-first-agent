import json
import os
from datetime import date, timedelta

from google import genai

from models import TripRequest, DayPlan, Place

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def validate_plans(request: TripRequest, plans: list[DayPlan]) -> list[str]:
    errors = []
    if len(plans) != request.days:
        errors.append(f"天数不对：要求 {request.days} 天，实际生成 {len(plans)} 天")
    all_names = []
    for plan in plans:
        if not 2 <= len(plan.places) <= 5:
            errors.append(f"Day {plan.day} 有 {len(plan.places)} 个地点，要求 2 到 5 个")
        all_names.extend(place.name for place in plan.places)
    for name in request.must_visit:
        if not any(name in place_name for place_name in all_names):
            errors.append(f"必须去的地点没有排进去：{name}")
    for name in request.avoid:
        if any(name in place_name for place_name in all_names):
            errors.append(f"出现了绝对不去的地点：{name}")
    seen = set()
    for name in all_names:
        if name in seen:
            errors.append(f"地点重复：{name}")
        seen.add(name)
    return errors


def _call_gemini(request: TripRequest, weather: list[str], correction: str = "") -> list[DayPlan]:
    client = genai.Client()
    prompt = f"""
你是一个旅行规划师。根据下面要求生成行程，只输出 JSON，不要输出解释文字，不要用 markdown 代码块。

目的地：{request.destination}
天数：{request.days}
出发日期：{request.start_date or "今天"}
偏好：{", ".join(request.preferences)}
必须去：{", ".join(request.must_visit) or "无"}
绝对不去：{", ".join(request.avoid) or "无"}
交通方式：{request.transport}
未来天气（从出发日开始，逐天对应）：
{chr(10).join(weather) or "无天气数据"}

天气要求：降雨概率超过 60% 的那天，优先排室内地点，户外摄影点放到晴天；温度高时中午不要排长时间户外步行。

要求：
1. 恰好 {request.days} 天，每天 3 到 4 个地点
2. 同一天地点按地理位置顺路排，不要来回折返
3. 地点名称必须准确，不要改名，不要编造不存在的地点
4. 绝对不去的地点一个都不能出现
5. highlight 写这个地点最值得看的一点，摄影相关优先
6. note 写实用提醒，没有就写空字符串
{correction}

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
            Place(name=p["name"], time=p["time"], highlight=p["highlight"], note=p.get("note", ""))
            for p in day_data["places"]
        ]
        plans.append(DayPlan(day=day_data["day"], title=day_data["title"], places=places))
    return plans


def generate_itinerary(request: TripRequest, weather: list[str] | None = None) -> list[DayPlan]:
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError("没有读到 GEMINI_API_KEY")
    correction = ""
    plans = []
    for attempt in range(1, 4):
        plans = _call_gemini(request, weather or [], correction)
        errors = validate_plans(request, plans)
        if not errors:
            print(f"校验通过（第 {attempt} 次生成）")
            return plans
        print(f"第 {attempt} 次校验不通过：")
        for error in errors:
            print(f"  - {error}")
        correction = "\n上一次生成有这些问题，这次必须改正：\n" + "\n".join(f"- {e}" for e in errors)
    print("重试 3 次仍有问题，先返回最后一次结果，请人工检查")
    return plans


def render_markdown(request: TripRequest, plans: list[DayPlan], weather: list[str] | None = None) -> str:
    try:
        start = date.fromisoformat(request.start_date) if request.start_date else date.today()
    except ValueError:
        start = date.today()
    lines = [f"# {request.destination} {request.days}天行程", ""]
    lines.append(f"- 出发日期：{start.isoformat()} {WEEKDAYS[start.weekday()]}")
    lines.append(f"- 偏好：{', '.join(request.preferences)}")
    lines.append(f"- 交通：{request.transport}")
    lines.append("")
    if weather:
        lines.append("## 天气")
        for line in weather:
            lines.append(f"- {line}")
        lines.append("")
    for plan in plans:
        day_date = start + timedelta(days=plan.day - 1)
        lines.append(f"## Day {plan.day}（{day_date.isoformat()} {WEEKDAYS[day_date.weekday()]}）：{plan.title}")
        for place in plan.places:
            lines.append(f"- **{place.time} {place.name}**：{place.highlight}")
            if place.note:
                lines.append(f"  - 备注：{place.note}")
        lines.append("")
    return "\n".join(lines)
