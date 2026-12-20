from dataclasses import dataclass, field

@dataclass
class Place:
    name: str
    time: str
    highlight: str
    note: str = ""

@dataclass
class DayPlan:
    day: int
    title: str
    places: list[Place] = field(default_factory=list)

@dataclass
class TripRequest:
    destination: str
    days: int
    preferences: list[str] = field(default_factory=list)
    must_visit: list[str] = field(default_factory=list)
    avoid: list[str] = field(default_factory=list)
    transport: str = "地铁+步行"
    start_date: str = ""
