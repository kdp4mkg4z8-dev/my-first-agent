from models import TripRequest, DayPlan, Place

def generate_itinerary(request: TripRequest) -> list[DayPlan]:
    # 第一步先写死新加坡示例，验证流程能跑通
    # 第二步这里会换成调用大模型
    if request.destination != "新加坡":
        raise ValueError("第一版示例只支持新加坡")

    return [
        DayPlan(day=1, title="滨海湾经典线", places=[
            Place("鱼尾狮公园", "09:00", "拍滨海湾全景，上午顺光", "早点去避开人流"),
            Place("滨海湾花园", "10:30", "超级树和云雾林", "云雾林需买票"),
            Place("滨海湾金沙空中花园", "17:30", "看日落和夜景交界", "提前订票"),
        ]),
        DayPlan(day=2, title="老城与美食", places=[
            Place("牛车水", "09:30", "佛牙寺、老街拍照", ""),
            Place("小印度", "14:00", "彩色建筑，街拍出片", "注意防晒补水"),
            Place("克拉码头", "19:00", "河边夜景和晚餐", ""),
        ]),
    ]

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
