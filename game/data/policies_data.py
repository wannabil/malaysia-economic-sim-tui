"""20 policy decisions with options and multi-variable effects."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PolicyOption:
    label: str
    description: str
    effects: dict[str, Any] = field(default_factory=dict)
    delay_months: int = 0


@dataclass
class PolicyDecision:
    id: str
    name: str
    description: str
    category: str  # fiscal, monetary, trade, social, structural
    options: list[PolicyOption] = field(default_factory=list)
    cooldown: int = 12
    available_from_turn: int = 0


ALL_POLICIES: list[PolicyDecision] = [
    PolicyDecision(
        id="tax_reform",
        name="Tax Reform",
        description="The current tax system faces criticism. Should Malaysia switch to a broader consumption tax?",
        category="fiscal",
        options=[
            PolicyOption("Keep SST", "Maintain Sales & Services Tax at current rate",
                         {"tax_type": "SST", "tax_rate": 0, "sentiment_sme": 3}),
            PolicyOption("Introduce GST 6%", "Broader base, lower rate. More revenue but hurts spending",
                         {"tax_type": "GST", "tax_rate": 6, "gov_revenue": 15, "inflation": 0.3, "sentiment_b40": -8, "sentiment_sme": -5}, 3),
            PolicyOption("Introduce GST 10%", "Aggressive revenue grab. Strong fiscal position but painful",
                         {"tax_type": "GST", "tax_rate": 10, "gov_revenue": 30, "inflation": 0.8, "sentiment_b40": -15, "sentiment_m40": -10, "investor": 5}, 3),
        ],
        cooldown=24,
    ),
    PolicyDecision(
        id="fuel_subsidy",
        name="Fuel Subsidy Rationalization",
        description="Fuel subsidies cost RM40+ billion a year. Petronas profits can't cover it forever.",
        category="fiscal",
        options=[
            PolicyOption("Blanket subsidy (RON95 at RM2.05)", "Everyone gets cheap fuel. Fiscal bleeding continues.",
                         {"fuel_subsidy_level": 3, "gov_spending": 5, "sentiment_b40": 5}),
            PolicyOption("Targeted subsidy (B40 only)", "Smart but hard to implement. Middle class feels the pinch.",
                         {"fuel_subsidy_level": 1, "gov_spending": -10, "inflation": 0.5, "sentiment_b40": 2, "sentiment_m40": -8}, 2),
            PolicyOption("Remove all subsidies", "Fiscal discipline. Political suicide?",
                         {"fuel_subsidy_level": 0, "gov_spending": -20, "inflation": 1.5, "sentiment_b40": -20, "sentiment_m40": -12, "sentiment_rural": -15}, 1),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="minimum_wage",
        name="Minimum Wage Adjustment",
        description="Workers demand higher wages. SMEs warn of closures. What's the right balance?",
        category="social",
        options=[
            PolicyOption("Maintain RM1,500", "No change. Workers unhappy, businesses relieved.",
                         {"sentiment_b40": -3, "sentiment_sme": 5}),
            PolicyOption("Raise to RM1,800", "Moderate increase. Some SME pressure.",
                         {"min_wage": 300, "avg_wage": 80, "sentiment_b40": 8, "sentiment_sme": -5, "unemployment": 0.2}, 2),
            PolicyOption("Raise to RM2,000", "Bold move. Workers celebrate, SMEs scramble.",
                         {"min_wage": 500, "avg_wage": 150, "sentiment_b40": 15, "sentiment_sme": -12, "unemployment": 0.5, "inflation": 0.3}, 2),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="opr_decision",
        name="OPR Recommendation",
        description="Bank Negara's Monetary Policy Committee meets. Growth vs inflation -- the eternal tradeoff.",
        category="monetary",
        options=[
            PolicyOption("Cut 25bps", "Stimulate growth, risk inflation. Ringgit may weaken.",
                         {"opr": -0.25, "gdp_growth": 0.3, "exchange_rate": 0.03, "property_index": 2}, 3),
            PolicyOption("Hold steady", "Status quo. No boat rocking.",
                         {"investor": 2}),
            PolicyOption("Raise 25bps", "Cool inflation, slow growth. Strengthen ringgit.",
                         {"opr": 0.25, "inflation": -0.2, "gdp_growth": -0.2, "exchange_rate": -0.03, "property_index": -2}, 3),
        ],
        cooldown=3,
    ),
    PolicyDecision(
        id="bumi_policy",
        name="Bumiputera Economic Policy",
        description="Bumiputera affirmative action remains politically charged. Reform vs status quo.",
        category="structural",
        options=[
            PolicyOption("Strengthen quotas", "More contracts, equity reserved for Bumiputera.",
                         {"bumi_policy_intensity": 3, "sentiment_rural": 10, "sentiment_b40": 5, "investor": -8, "fdi_inflow": -5}),
            PolicyOption("Maintain current policy", "No change to existing programs.",
                         {"sentiment_rural": 2}),
            PolicyOption("Needs-based reform", "Shift to income-based criteria regardless of race.",
                         {"bumi_policy_intensity": 0, "investor": 10, "fdi_inflow": 8, "sentiment_rural": -12, "sentiment_b40": -8, "sentiment_t20": 5}, 6),
        ],
        cooldown=24,
    ),
    PolicyDecision(
        id="foreign_workers",
        name="Foreign Worker Policy",
        description="Malaysia depends on millions of foreign workers. Tighten or open the gates?",
        category="social",
        options=[
            PolicyOption("Open borders", "Cheap labor floods in. Wages stay low, businesses happy.",
                         {"foreign_worker_policy": 0, "sentiment_sme": 8, "unemployment": -0.3, "avg_wage": -50, "sentiment_b40": -5}),
            PolicyOption("Maintain current quota", "Balanced approach.",
                         {"sentiment_sme": 2}),
            PolicyOption("Restrict heavily", "Force automation and local hiring. Short-term pain.",
                         {"foreign_worker_policy": 2, "sentiment_sme": -10, "unemployment": -0.5, "avg_wage": 100, "sector:Construction:health": -8, "sector:Agriculture:health": -8}, 3),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="infra_megaproject",
        name="Infrastructure Mega-Project",
        description="A proposed high-speed rail / MRT expansion could transform the economy -- or burden it with debt.",
        category="fiscal",
        options=[
            PolicyOption("Approve full project (RM80B)", "Massive construction boom. Debt spike. Long-term connectivity.",
                         {"infra_spending": 5, "gov_spending": 30, "sector:Construction:health": 20, "sector:Logistics & Ports:health": 10, "gdp_growth": 0.5, "gov_debt_gdp": 3}, 6),
            PolicyOption("Scale down (RM30B)", "Moderate investment. Less risk, less impact.",
                         {"infra_spending": 2, "gov_spending": 10, "sector:Construction:health": 8, "gdp_growth": 0.2, "gov_debt_gdp": 1}, 4),
            PolicyOption("Cancel / postpone", "Save money. Construction sector suffers.",
                         {"sector:Construction:health": -10, "sentiment_sme": -5, "gov_spending": -5}),
        ],
        cooldown=36,
    ),
    PolicyDecision(
        id="property_cooling",
        name="Property Market Measures",
        description="Property prices are squeezing young buyers. Should the government intervene?",
        category="fiscal",
        options=[
            PolicyOption("Stamp duty hike on 2nd+ properties", "Cool speculation. Developers unhappy.",
                         {"property_index": -5, "sector:Property:health": -8, "sentiment_youth": 5, "sentiment_corporate": -3}),
            PolicyOption("Tighter LTV ratio (max 70%)", "Reduce leverage. Slower sales.",
                         {"property_index": -3, "household_debt_gdp": -1, "sector:Property:health": -5}),
            PolicyOption("No intervention", "Let the market decide.",
                         {"property_index": 2, "sector:Property:health": 3, "sentiment_youth": -3}),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="digital_economy",
        name="Digital Economy Push",
        description="Malaysia aims to become a regional digital hub. How aggressively should we push?",
        category="structural",
        options=[
            PolicyOption("Tax holidays for tech firms", "Attract FDI, lose short-term revenue.",
                         {"sector:Tech & Data Centers:health": 15, "sector:E-Commerce:health": 8, "fdi_inflow": 8, "gov_revenue": -5}, 3),
            PolicyOption("Mandatory SME digitization", "Force modernization. SMEs struggle short-term.",
                         {"sector:E-Commerce:health": 10, "sector:Tech & Data Centers:health": 5, "sentiment_sme": -8, "gdp_growth": 0.2}, 6),
            PolicyOption("Status quo", "Let organic growth continue.",
                         {}),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="education_reform",
        name="Education Reform",
        description="Malaysia's workforce needs upgrading. Where should education money go?",
        category="social",
        options=[
            PolicyOption("STEM focus + 20% budget increase", "Build future workforce. Expensive.",
                         {"education_spending": 4, "brain_drain_rate": -3, "gov_spending": 8, "sentiment_youth": 5}, 12),
            PolicyOption("Vocational / TVET push", "Practical skills for industry needs.",
                         {"education_spending": 2, "unemployment": -0.3, "sector:Manufacturing:health": 5, "sentiment_b40": 3}, 6),
            PolicyOption("Maintain current system", "No disruption.",
                         {"brain_drain_rate": 2}),
        ],
        cooldown=24,
    ),
    PolicyDecision(
        id="petronas_dividend",
        name="Petronas Dividend Policy",
        description="Petronas is the government's cash cow. Squeeze more or let it reinvest?",
        category="fiscal",
        options=[
            PolicyOption("Increase dividend 30%", "More budget room. Less Petronas investment.",
                         {"gov_revenue": 12, "sector:Oil & Gas:health": -8, "fdi_inflow": -3}),
            PolicyOption("Maintain current dividend", "Status quo.",
                         {}),
            PolicyOption("Reduce dividend for reinvestment", "Petronas grows. Budget tightens.",
                         {"gov_revenue": -8, "sector:Oil & Gas:health": 8, "fdi_inflow": 3, "gov_spending": -5}),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="ee_incentive",
        name="E&E Sector Incentive Package",
        description="Semiconductor companies are choosing between Malaysia and Vietnam. Sweeten the deal?",
        category="trade",
        options=[
            PolicyOption("Mega incentives (10yr tax holiday)", "Win the chip war. Revenue sacrifice.",
                         {"sector:Semiconductors:health": 18, "fdi_inflow": 15, "gov_revenue": -8, "sentiment_youth": 3}, 6),
            PolicyOption("Moderate incentives", "Competitive but not desperate.",
                         {"sector:Semiconductors:health": 8, "fdi_inflow": 5, "gov_revenue": -3}, 3),
            PolicyOption("No special treatment", "Level playing field.",
                         {"sentiment_sme": 3}),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="green_transition",
        name="Green Energy Transition",
        description="Climate pressure mounts. Transition to renewables or protect fossil fuel jobs?",
        category="structural",
        options=[
            PolicyOption("Carbon tax (RM25/ton)", "Revenue + green signal. Industry costs rise.",
                         {"gov_revenue": 5, "sector:Oil & Gas:health": -5, "sector:Manufacturing:health": -3, "investor": 5, "inflation": 0.2}, 6),
            PolicyOption("Renewable energy mandates", "30% RE by 2030. Infrastructure investment needed.",
                         {"gov_spending": 5, "sector:Construction:health": 5, "sector:Oil & Gas:health": -3, "investor": 3}, 12),
            PolicyOption("Delay transition", "Protect current jobs. Climate risk grows.",
                         {"sector:Oil & Gas:health": 3, "investor": -3}),
        ],
        cooldown=24,
    ),
    PolicyDecision(
        id="healthcare",
        name="Healthcare Policy",
        description="Public hospitals are overcrowded. How should healthcare be expanded?",
        category="social",
        options=[
            PolicyOption("Expand public healthcare (budget +25%)", "Better access. Heavy fiscal cost.",
                         {"healthcare_spending": 3, "gov_spending": 8, "sentiment_b40": 8, "sentiment_rural": 5}),
            PolicyOption("PPP model (public-private)", "Moderate spending. Mixed results.",
                         {"healthcare_spending": 1, "gov_spending": 3, "sentiment_corporate": 3, "sentiment_b40": 2}),
            PolicyOption("Status quo", "No additional spending.",
                         {"sentiment_b40": -3}),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="housing",
        name="Affordable Housing Policy",
        description="Millions can't afford homes. Government intervention or market forces?",
        category="social",
        options=[
            PolicyOption("Build 100K affordable homes", "Direct action. Expensive. Takes years.",
                         {"gov_spending": 12, "sector:Construction:health": 12, "property_index": -3, "sentiment_youth": 8, "sentiment_b40": 8}, 12),
            PolicyOption("Rent-to-own scheme", "Lower barrier to entry. Budget-friendly.",
                         {"gov_spending": 3, "property_index": -1, "sentiment_youth": 5, "sentiment_b40": 5}, 6),
            PolicyOption("Let market decide", "Hands off.",
                         {"sentiment_youth": -5, "sentiment_b40": -3}),
        ],
        cooldown=24,
    ),
    PolicyDecision(
        id="trade_strategy",
        name="Trade Strategy",
        description="Malaysia's trade partners are shifting. Who do we bet on?",
        category="trade",
        options=[
            PolicyOption("Pivot to ASEAN", "Deepen regional integration. Less exposure to superpowers.",
                         {"trade_balance": 3, "sector:Logistics & Ports:health": 5, "fdi_inflow": 3}, 6),
            PolicyOption("Deepen China ties", "Belt & Road projects. Strategic dependence risk.",
                         {"trade_balance": 5, "sector:Construction:health": 8, "fdi_inflow": 8, "investor": -3}, 6),
            PolicyOption("Diversify globally", "EU, Middle East, India. Slower but safer.",
                         {"trade_balance": 2, "fdi_inflow": 5, "investor": 5}, 12),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="anticorruption",
        name="Anti-Corruption Drive",
        description="Corruption undermines growth and governance. How far will you go?",
        category="structural",
        options=[
            PolicyOption("New MACC powers + asset declaration", "Serious reform. Powerful enemies.",
                         {"corruption_index": 8, "investor": 8, "sentiment_overall": 5, "fdi_inflow": 3}, 6),
            PolicyOption("Transparency Act", "Moderate reform. Some improvement.",
                         {"corruption_index": 3, "investor": 3, "sentiment_overall": 2}, 3),
            PolicyOption("Symbolic gestures", "Announce a committee. Nothing changes.",
                         {"corruption_index": -1, "sentiment_overall": -3}),
        ],
        cooldown=18,
    ),
    PolicyDecision(
        id="epf_policy",
        name="EPF Policy",
        description="EPF withdrawal demands grow louder. Protect retirement or help now?",
        category="social",
        options=[
            PolicyOption("Allow limited withdrawal (RM10K)", "Immediate relief. Less retirement savings.",
                         {"household_debt_gdp": 1, "sentiment_b40": 10, "sentiment_m40": 5, "epf_rate": -0.3}),
            PolicyOption("No withdrawal, increase contribution", "Long-term good. Short-term tight.",
                         {"household_debt_gdp": -0.5, "sentiment_b40": -5, "avg_wage": -30}),
            PolicyOption("Maintain current rules", "Status quo.",
                         {}),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="tourism_visa",
        name="Tourism Visa Policy",
        description="Tourism is a key growth driver. Open the doors wider?",
        category="trade",
        options=[
            PolicyOption("Visa-free for 30 countries", "Tourist flood. Security concerns.",
                         {"sector:Tourism:health": 15, "sector:E-Commerce:health": 3, "exchange_rate": -0.02, "sentiment_sme": 5}, 3),
            PolicyOption("Premium visa (wealthy tourists)", "Higher quality, lower volume.",
                         {"sector:Tourism:health": 5, "sector:Property:health": 3, "fdi_inflow": 2}),
            PolicyOption("Maintain current policy", "No change.",
                         {}),
        ],
        cooldown=12,
    ),
    PolicyDecision(
        id="subsidy_package",
        name="Subsidy Rationalization Package",
        description="A comprehensive plan to reform Malaysia's massive subsidy bill. Political dynamite.",
        category="fiscal",
        options=[
            PolicyOption("Gradual 3-year phase-out", "Slow and steady. Markets approve. People grumble.",
                         {"fuel_subsidy_level": -1, "gov_spending": -8, "inflation": 0.5, "sentiment_b40": -8, "investor": 5}, 6),
            PolicyOption("Immediate across-the-board cut", "Rip the band-aid off. Shock therapy.",
                         {"fuel_subsidy_level": -2, "gov_spending": -18, "inflation": 2.0, "sentiment_b40": -20, "sentiment_m40": -12, "investor": 8}, 1),
            PolicyOption("Expand subsidies", "Popular but fiscally ruinous.",
                         {"fuel_subsidy_level": 1, "gov_spending": 10, "sentiment_b40": 10, "sentiment_rural": 8, "investor": -5, "gov_debt_gdp": 2}),
        ],
        cooldown=24,
    ),
]

POLICY_MAP: dict[str, PolicyDecision] = {p.id: p for p in ALL_POLICIES}
