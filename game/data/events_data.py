"""20 random events with conditions, effects, choices, and cooldowns."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EventChoice:
    label: str
    effects: dict[str, Any] = field(default_factory=dict)
    description: str = ""


@dataclass
class GameEvent:
    id: str
    name: str
    description: str
    category: str  # global, domestic, political, climate
    probability: float  # per month, 0-1
    duration: int = 3  # months the effect lasts
    cooldown: int = 12
    effects: dict[str, Any] = field(default_factory=dict)
    choices: list[EventChoice] = field(default_factory=list)
    condition: str = ""  # expression hint for conditional probability


ALL_EVENTS: list[GameEvent] = [
    GameEvent(
        id="semiconductor_boom",
        name="Global Semiconductor Boom",
        description="Surging AI demand drives a worldwide chip shortage. Malaysian E&E factories are running at full capacity with orders pouring in from every direction.",
        category="global",
        probability=0.04,
        duration=6,
        effects={"sector:Semiconductors:health": 20, "fdi_inflow": 10, "gdp_growth": 0.5},
        condition="global_chip_demand > 65",
    ),
    GameEvent(
        id="palm_oil_crash",
        name="Palm Oil Price Crash",
        description="Indonesia floods the market with CPO. Prices plummet 40%, devastating Malaysian plantation companies and export revenue.",
        category="global",
        probability=0.03,
        duration=4,
        effects={"cpo_price": -1600, "sector:Palm Oil:health": -25, "trade_balance": -5},
    ),
    GameEvent(
        id="oil_spike",
        name="Brent Crude Hits $120",
        description="Middle East tensions send oil past $120/barrel. Petronas profits soar but subsidy bills explode. The government faces a fiscal nightmare.",
        category="global",
        probability=0.04,
        duration=4,
        effects={"brent_price": 40, "sector:Oil & Gas:health": 15, "inflation": 1.5},
        choices=[
            EventChoice("Absorb subsidy cost", {"gov_spending": 15, "fuel_price": 0}, "Keep fuel price at RM2.05, government pays the difference"),
            EventChoice("Pass to consumers", {"fuel_price": 1.0, "inflation": 1.0, "sentiment_b40": -15}, "Let pump prices rise, anger the rakyat"),
        ],
    ),
    GameEvent(
        id="us_china_war",
        name="US-China Trade War Escalation",
        description="New tariffs on Chinese goods push companies to relocate to Southeast Asia. Malaysia benefits from trade diversion but faces geopolitical pressure to pick sides.",
        category="global",
        probability=0.05,
        duration=6,
        effects={"fdi_inflow": 8, "sector:Semiconductors:health": 10, "investor": -5},
        choices=[
            EventChoice("Stay neutral", {"fdi_inflow": 5, "investor": 3}, "Maintain strategic ambiguity"),
            EventChoice("Court US investment", {"fdi_inflow": 12, "sector:Tech & Data Centers:health": 10, "sentiment_investor": 5}, "Risk angering China"),
            EventChoice("Deepen China ties", {"trade_balance": 5, "sector:Construction:health": 8}, "Risk US sanctions"),
        ],
    ),
    GameEvent(
        id="klang_flood",
        name="Klang Valley Mega Flood",
        description="Unprecedented rainfall submerges Shah Alam and Klang. Thousands displaced, infrastructure damaged, supply chains disrupted.",
        category="climate",
        probability=0.06,
        duration=3,
        effects={"gdp_growth": -1.0, "sector:Construction:health": -10, "sentiment_b40": -10, "gov_spending": 5},
        condition="month in (11, 12, 1)",
        choices=[
            EventChoice("Emergency relief + reconstruction", {"gov_spending": 10, "sector:Construction:health": 15, "sentiment_b40": 8}, "Spend big on recovery"),
            EventChoice("Minimal response", {"sentiment_b40": -15, "sentiment_rural": -10}, "Save money, lose support"),
        ],
    ),
    GameEvent(
        id="corruption_scandal",
        name="Political Corruption Scandal",
        description="A massive corruption probe reveals billions in misappropriated funds. Public outrage erupts. Foreign investors grow nervous.",
        category="political",
        probability=0.04,
        duration=4,
        effects={"corruption_index": -8, "sentiment_overall": -10, "investor": -10, "fdi_inflow": -5},
        condition="corruption_index < 55",
    ),
    GameEvent(
        id="china_tourism",
        name="China Tourism Wave",
        description="China lifts all outbound travel restrictions. Millions of Chinese tourists flood into Malaysia, filling hotels and malls.",
        category="global",
        probability=0.04,
        duration=5,
        effects={"sector:Tourism:health": 25, "sector:E-Commerce:health": 5, "exchange_rate": -0.05},
    ),
    GameEvent(
        id="ringgit_attack",
        name="Ringgit Speculative Attack",
        description="Currency speculators target the ringgit. BNM's forex reserves are tested as the MYR plunges against the dollar.",
        category="global",
        probability=0.03,
        duration=3,
        effects={"exchange_rate": 0.40, "inflation": 1.0, "investor": -15},
        condition="gov_debt_gdp > 65",
        choices=[
            EventChoice("Defend the ringgit (raise OPR)", {"opr": 0.5, "exchange_rate": -0.15, "gdp_growth": -0.5}, "Burn reserves and hike rates"),
            EventChoice("Let it float", {"exchange_rate": 0.20, "sector:Manufacturing:health": 5, "inflation": 0.5}, "Cheaper MYR helps exports"),
            EventChoice("Capital controls", {"investor": -20, "exchange_rate": -0.10}, "1998 playbook, spook investors"),
        ],
    ),
    GameEvent(
        id="global_recession",
        name="Global Recession",
        description="The world economy enters recession. Demand collapses across all major trading partners. Malaysia cannot escape the downturn.",
        category="global",
        probability=0.02,
        duration=8,
        effects={"global_demand": -20, "gdp_growth": -2.0, "unemployment": 1.5, "trade_balance": -10, "fdi_inflow": -15},
    ),
    GameEvent(
        id="datacenter_johor",
        name="Tech Giant Data Center in Johor",
        description="A major US tech company announces a RM20 billion data center investment in Johor. Thousands of jobs promised.",
        category="domestic",
        probability=0.04,
        duration=6,
        effects={"fdi_inflow": 15, "sector:Tech & Data Centers:health": 18, "sector:Construction:health": 8, "sentiment_youth": 5},
    ),
    GameEvent(
        id="pandemic_wave",
        name="Pandemic Wave",
        description="A new respiratory virus variant causes a healthcare crisis. Movement restrictions return. Economic activity plummets.",
        category="global",
        probability=0.02,
        duration=4,
        effects={"gdp_growth": -2.5, "sector:Tourism:health": -30, "gov_spending": 8, "unemployment": 1.0},
        choices=[
            EventChoice("Strict lockdown", {"gdp_growth": -1.5, "sector:Tourism:health": -15, "sentiment_sme": -15}, "Flatten the curve, crush the economy"),
            EventChoice("Targeted restrictions", {"gdp_growth": -0.5, "unemployment": 0.5}, "Balance health and economy"),
            EventChoice("Stay open", {"unemployment": -0.3, "sentiment_b40": -5}, "Risk healthcare collapse"),
        ],
    ),
    GameEvent(
        id="indo_palm_ban",
        name="Indonesian Palm Oil Export Ban",
        description="Indonesia bans CPO exports to control domestic cooking oil prices. Malaysian palm oil prices surge as global buyers scramble.",
        category="global",
        probability=0.03,
        duration=3,
        effects={"cpo_price": 1200, "sector:Palm Oil:health": 20, "trade_balance": 8},
    ),
    GameEvent(
        id="rcep_expansion",
        name="RCEP Trade Deal Expansion",
        description="New RCEP protocols slash tariffs further. Malaysian manufacturers gain improved access to 15 Asian economies.",
        category="global",
        probability=0.03,
        duration=6,
        effects={"trade_balance": 5, "sector:Manufacturing:health": 10, "sector:Logistics & Ports:health": 8, "fdi_inflow": 5},
    ),
    GameEvent(
        id="epf_disappoint",
        name="EPF Dividend Disappoints",
        description="EPF announces a 3.5% dividend, well below expectations. Workers are furious. Calls grow for i-Akaun withdrawals.",
        category="domestic",
        probability=0.04,
        duration=3,
        effects={"epf_rate": -2.0, "sentiment_b40": -8, "sentiment_m40": -10},
        choices=[
            EventChoice("Allow emergency EPF withdrawal", {"household_debt_gdp": 2, "sentiment_b40": 10, "epf_rate": -0.5}, "Short-term relief, long-term risk"),
            EventChoice("No withdrawals", {"sentiment_b40": -5, "sentiment_m40": -5}, "Protect retirement savings"),
        ],
    ),
    GameEvent(
        id="property_bubble",
        name="Property Bubble Warning by BNM",
        description="Bank Negara flags unsustainable property speculation. Overhang of unsold units hits record levels.",
        category="domestic",
        probability=0.04,
        duration=4,
        effects={"property_index": -10, "sector:Property:health": -15, "sector:Construction:health": -5},
        choices=[
            EventChoice("Cooling measures", {"property_index": -8, "sector:Property:health": -10, "sentiment_youth": 5}, "Stamp duty + LTV curbs"),
            EventChoice("Do nothing", {"property_index": 3, "sector:Property:health": 3}, "Let the market self-correct"),
        ],
    ),
    GameEvent(
        id="brain_drain_crisis",
        name="Brain Drain Crisis Report",
        description="World Bank report reveals 2 million Malaysians working overseas, mostly skilled professionals. Talent shortage worsens across key sectors.",
        category="domestic",
        probability=0.04,
        duration=5,
        effects={"brain_drain_rate": 10, "sector:Tech & Data Centers:health": -8, "sector:Semiconductors:health": -5, "avg_wage": 50},
        condition="brain_drain_rate > 35",
    ),
    GameEvent(
        id="commodity_supercycle",
        name="Commodity Supercycle",
        description="A global infrastructure boom drives commodity prices to multi-year highs. Malaysia's resource sectors celebrate.",
        category="global",
        probability=0.02,
        duration=6,
        effects={"brent_price": 20, "cpo_price": 800, "sector:Oil & Gas:health": 15, "sector:Palm Oil:health": 15, "trade_balance": 10, "exchange_rate": -0.10},
    ),
    GameEvent(
        id="east_coast_disaster",
        name="East Coast Climate Disaster",
        description="Catastrophic flooding destroys crops and fishing villages across Kelantan, Terengganu, and Pahang. Agricultural output collapses.",
        category="climate",
        probability=0.04,
        duration=4,
        effects={"sector:Agriculture:health": -25, "gdp_growth": -0.5, "sentiment_rural": -15, "gov_spending": 5},
        condition="month in (11, 12, 1)",
    ),
    GameEvent(
        id="foreign_worker_crackdown",
        name="Foreign Worker Crackdown",
        description="Immigration raids sweep construction sites and plantations. Thousands of undocumented workers detained, creating labor shortages.",
        category="domestic",
        probability=0.04,
        duration=3,
        effects={"sector:Construction:health": -12, "sector:Agriculture:health": -10, "avg_wage": 80, "sentiment_sme": -10},
    ),
    GameEvent(
        id="fintech_disruption",
        name="Fintech / Digital Bank Disruption",
        description="Digital banks launch aggressive deposit rates and micro-lending. Traditional banks and Islamic finance face competitive pressure.",
        category="domestic",
        probability=0.04,
        duration=5,
        effects={"sector:Islamic Finance:health": -5, "sector:E-Commerce:health": 10, "sector:Tech & Data Centers:health": 8},
        choices=[
            EventChoice("Encourage innovation", {"sector:Islamic Finance:health": 5, "sector:Tech & Data Centers:health": 5, "investor": 3}, "Sandbox regulation"),
            EventChoice("Protect incumbents", {"sector:Islamic Finance:health": 8, "sector:Tech & Data Centers:health": -5, "investor": -3}, "Restrict digital bank licenses"),
        ],
    ),
]

EVENT_MAP: dict[str, GameEvent] = {e.id: e for e in ALL_EVENTS}
