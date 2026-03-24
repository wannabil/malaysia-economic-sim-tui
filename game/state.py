from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any


class GameMode(str, Enum):
    PM = "pm"
    TYCOON = "tycoon"
    CITIZEN = "citizen"


class TaxType(str, Enum):
    SST = "SST"
    GST = "GST"


class Region(str, Enum):
    KLANG_VALLEY = "Klang Valley"
    PENANG = "Penang"
    JOHOR = "Johor"
    SABAH = "Sabah"
    SARAWAK = "Sarawak"


class SectorID(str, Enum):
    OIL_GAS = "Oil & Gas"
    PALM_OIL = "Palm Oil"
    SEMICONDUCTORS = "Semiconductors"
    TOURISM = "Tourism"
    CONSTRUCTION = "Construction"
    PROPERTY = "Property"
    ISLAMIC_FINANCE = "Islamic Finance"
    LOGISTICS = "Logistics & Ports"
    ECOMMERCE = "E-Commerce"
    AGRICULTURE = "Agriculture"
    MANUFACTURING = "Manufacturing"
    TECH = "Tech & Data Centers"


SECTOR_LIST: list[SectorID] = list(SectorID)


@dataclass
class SectorState:
    health: float = 60.0
    growth: float = 0.0
    employment_share: float = 0.0
    export_share: float = 0.0
    gdp_share: float = 0.0
    revenue: float = 0.0


@dataclass
class MacroState:
    gdp: float = 1750.0
    gdp_growth: float = 4.5
    inflation: float = 2.5
    cpi_index: float = 100.0
    unemployment: float = 3.5
    opr: float = 3.0
    exchange_rate: float = 4.45
    gov_debt_gdp: float = 62.0
    gov_revenue: float = 303.0
    gov_spending: float = 315.0
    trade_balance: float = 12.0
    fdi_inflow: float = 55.0
    current_account: float = 15.0
    fuel_price: float = 2.05
    min_wage: float = 1500.0
    avg_wage: float = 3200.0
    household_debt_gdp: float = 82.0
    epf_rate: float = 5.5
    poverty_rate: float = 6.2
    corruption_index: float = 50.0
    brain_drain_rate: float = 40.0
    property_index: float = 100.0
    brent_price: float = 80.0
    cpo_price: float = 4000.0
    us_fed_rate: float = 5.25
    global_demand: float = 50.0
    global_chip_demand: float = 60.0


@dataclass
class SentimentState:
    b40: float = 50.0
    m40: float = 50.0
    t20: float = 50.0
    sme: float = 50.0
    corporate: float = 50.0
    youth: float = 45.0
    rural: float = 50.0
    investor: float = 55.0

    @property
    def overall(self) -> float:
        weights = {
            "b40": 0.25, "m40": 0.25, "t20": 0.10,
            "sme": 0.10, "corporate": 0.05, "youth": 0.10,
            "rural": 0.10, "investor": 0.05,
        }
        return sum(getattr(self, k) * w for k, w in weights.items())


@dataclass
class PolicyState:
    tax_type: str = "SST"
    tax_rate: float = 6.0
    fuel_subsidy_level: int = 3  # 0=none,1=targeted,2=partial,3=blanket
    bumi_policy_intensity: int = 2  # 0=liberal,1=moderate,2=maintain,3=strengthen
    foreign_worker_policy: int = 1  # 0=open,1=moderate,2=restrictive
    infra_spending: float = 18.0
    education_spending: float = 16.0
    healthcare_spending: float = 10.0
    subsidy_spending: float = 22.0
    defense_other: float = 34.0


# ── Mode-specific player states ──────────────────────────────────────────

@dataclass
class PMState:
    term_months: int = 60
    months_served: int = 0
    policies_enacted: list[str] = field(default_factory=list)
    gdp_growth_history: list[float] = field(default_factory=list)
    consecutive_negative_quarters: int = 0


@dataclass
class Business:
    name: str = ""
    sector: str = ""
    region: str = "Klang Valley"
    investment: float = 0.0
    employees: int = 0
    revenue: float = 0.0
    costs: float = 0.0
    market_share: float = 0.0

    @property
    def profit(self) -> float:
        return self.revenue - self.costs


@dataclass
class TycoonState:
    capital: float = 500_000.0
    net_worth: float = 500_000.0
    businesses: list[Business] = field(default_factory=list)
    loans: float = 0.0
    loan_interest: float = 0.0
    months_negative: int = 0


@dataclass
class CitizenState:
    career: str = "Office Worker"
    sector: str = "Manufacturing"
    region: str = "Klang Valley"
    bracket: str = "M40"
    income: float = 3200.0
    savings: float = 15000.0
    epf_balance: float = 45000.0
    investments: float = 0.0
    monthly_expenses: float = 2400.0
    rent: float = 800.0
    food: float = 600.0
    transport: float = 300.0
    utilities: float = 200.0
    discretionary: float = 500.0
    skill_level: float = 50.0
    months_broke: int = 0
    side_hustle_income: float = 0.0


# ── Delayed effect ────────────────────────────────────────────────────────

@dataclass
class DelayedEffect:
    description: str
    remaining_months: int
    effects: dict[str, float] = field(default_factory=dict)


# ── News / history ────────────────────────────────────────────────────────

@dataclass
class NewsItem:
    month: int
    year: int
    headline: str
    category: str = "general"


# ── Top-level game state ─────────────────────────────────────────────────

@dataclass
class GameState:
    mode: str = "pm"
    month: int = 1  # 1-12
    year: int = 2024
    turn: int = 0
    macro: MacroState = field(default_factory=MacroState)
    sectors: dict[str, SectorState] = field(default_factory=dict)
    sentiment: SentimentState = field(default_factory=SentimentState)
    policy: PolicyState = field(default_factory=PolicyState)
    pm: PMState = field(default_factory=PMState)
    tycoon: TycoonState = field(default_factory=TycoonState)
    citizen: CitizenState = field(default_factory=CitizenState)
    delayed_effects: list[DelayedEffect] = field(default_factory=list)
    active_events: list[dict[str, Any]] = field(default_factory=list)
    event_cooldowns: dict[str, int] = field(default_factory=dict)
    news: list[NewsItem] = field(default_factory=list)
    history: dict[str, list[float]] = field(default_factory=dict)
    game_over: bool = False
    game_over_reason: str = ""
    victory: bool = False

    @property
    def date_str(self) -> str:
        months = [
            "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ]
        return f"{months[self.month]} {self.year}"

    def record_history(self) -> None:
        keys = [
            "gdp_growth", "inflation", "unemployment", "exchange_rate",
            "opr", "gov_debt_gdp", "property_index", "approval",
        ]
        for k in keys:
            if k not in self.history:
                self.history[k] = []
        self.history["gdp_growth"].append(self.macro.gdp_growth)
        self.history["inflation"].append(self.macro.inflation)
        self.history["unemployment"].append(self.macro.unemployment)
        self.history["exchange_rate"].append(self.macro.exchange_rate)
        self.history["opr"].append(self.macro.opr)
        self.history["gov_debt_gdp"].append(self.macro.gov_debt_gdp)
        self.history["property_index"].append(self.macro.property_index)
        self.history["approval"].append(self.sentiment.overall)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, default=str)

    @classmethod
    def from_json(cls, data: str) -> GameState:
        d = json.loads(data)
        gs = cls()
        gs.mode = d.get("mode", "pm")
        gs.month = d.get("month", 1)
        gs.year = d.get("year", 2024)
        gs.turn = d.get("turn", 0)
        gs.macro = MacroState(**d.get("macro", {}))
        gs.sectors = {
            k: SectorState(**v) for k, v in d.get("sectors", {}).items()
        }
        gs.sentiment = SentimentState(**d.get("sentiment", {}))
        gs.policy = PolicyState(**d.get("policy", {}))
        gs.pm = PMState(**{k: v for k, v in d.get("pm", {}).items() if k != "policies_enacted" and k != "gdp_growth_history"})
        gs.pm.policies_enacted = d.get("pm", {}).get("policies_enacted", [])
        gs.pm.gdp_growth_history = d.get("pm", {}).get("gdp_growth_history", [])
        gs.tycoon = TycoonState(
            capital=d.get("tycoon", {}).get("capital", 500000),
            net_worth=d.get("tycoon", {}).get("net_worth", 500000),
            loans=d.get("tycoon", {}).get("loans", 0),
            loan_interest=d.get("tycoon", {}).get("loan_interest", 0),
            months_negative=d.get("tycoon", {}).get("months_negative", 0),
            businesses=[Business(**b) for b in d.get("tycoon", {}).get("businesses", [])],
        )
        gs.citizen = CitizenState(**d.get("citizen", {}))
        gs.delayed_effects = [DelayedEffect(**e) for e in d.get("delayed_effects", [])]
        gs.news = [NewsItem(**n) for n in d.get("news", [])]
        gs.history = d.get("history", {})
        gs.game_over = d.get("game_over", False)
        gs.game_over_reason = d.get("game_over_reason", "")
        gs.victory = d.get("victory", False)
        return gs
