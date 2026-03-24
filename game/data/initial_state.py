"""Malaysia ~2024 baseline values for the simulation."""

from game.state import (
    GameState, MacroState, SectorState, SentimentState, PolicyState,
    PMState, TycoonState, CitizenState, SectorID,
)


SECTOR_DEFAULTS: dict[str, dict] = {
    SectorID.OIL_GAS: dict(
        health=65, growth=1.5, employment_share=3.0,
        export_share=18.0, gdp_share=7.0, revenue=85.0,
    ),
    SectorID.PALM_OIL: dict(
        health=60, growth=2.0, employment_share=5.0,
        export_share=12.0, gdp_share=5.0, revenue=55.0,
    ),
    SectorID.SEMICONDUCTORS: dict(
        health=70, growth=6.0, employment_share=7.0,
        export_share=28.0, gdp_share=12.0, revenue=160.0,
    ),
    SectorID.TOURISM: dict(
        health=62, growth=8.0, employment_share=10.0,
        export_share=5.0, gdp_share=6.0, revenue=80.0,
    ),
    SectorID.CONSTRUCTION: dict(
        health=58, growth=3.0, employment_share=9.0,
        export_share=1.0, gdp_share=4.5, revenue=65.0,
    ),
    SectorID.PROPERTY: dict(
        health=55, growth=2.0, employment_share=3.0,
        export_share=0.5, gdp_share=3.5, revenue=50.0,
    ),
    SectorID.ISLAMIC_FINANCE: dict(
        health=68, growth=5.0, employment_share=3.0,
        export_share=3.0, gdp_share=8.0, revenue=110.0,
    ),
    SectorID.LOGISTICS: dict(
        health=63, growth=4.0, employment_share=5.0,
        export_share=6.0, gdp_share=5.5, revenue=75.0,
    ),
    SectorID.ECOMMERCE: dict(
        health=72, growth=12.0, employment_share=4.0,
        export_share=2.0, gdp_share=4.0, revenue=55.0,
    ),
    SectorID.AGRICULTURE: dict(
        health=50, growth=1.0, employment_share=10.0,
        export_share=4.0, gdp_share=7.0, revenue=90.0,
    ),
    SectorID.MANUFACTURING: dict(
        health=62, growth=3.5, employment_share=16.0,
        export_share=18.0, gdp_share=22.0, revenue=300.0,
    ),
    SectorID.TECH: dict(
        health=70, growth=15.0, employment_share=2.0,
        export_share=2.5, gdp_share=3.5, revenue=45.0,
    ),
}


CAREER_OPTIONS = {
    "Office Worker":      dict(sector=SectorID.MANUFACTURING, income=3200, bracket="M40"),
    "Oil & Gas Engineer":  dict(sector=SectorID.OIL_GAS, income=5500, bracket="M40"),
    "Plantation Worker":  dict(sector=SectorID.PALM_OIL, income=1800, bracket="B40"),
    "Software Developer": dict(sector=SectorID.TECH, income=5000, bracket="M40"),
    "Tour Guide":         dict(sector=SectorID.TOURISM, income=2200, bracket="B40"),
    "Construction Worker": dict(sector=SectorID.CONSTRUCTION, income=2000, bracket="B40"),
    "Property Agent":     dict(sector=SectorID.PROPERTY, income=3500, bracket="M40"),
    "Bank Officer":       dict(sector=SectorID.ISLAMIC_FINANCE, income=4000, bracket="M40"),
    "Grab Driver":        dict(sector=SectorID.ECOMMERCE, income=2800, bracket="B40"),
    "Farmer":             dict(sector=SectorID.AGRICULTURE, income=1600, bracket="B40"),
    "Factory Technician": dict(sector=SectorID.SEMICONDUCTORS, income=3800, bracket="M40"),
    "Logistics Operator": dict(sector=SectorID.LOGISTICS, income=2600, bracket="B40"),
}


def create_initial_state(mode: str = "pm") -> GameState:
    sectors = {}
    for sid, defaults in SECTOR_DEFAULTS.items():
        sectors[sid] = SectorState(**defaults)

    gs = GameState(
        mode=mode,
        month=1,
        year=2024,
        turn=0,
        macro=MacroState(
            gdp=1750.0,
            gdp_growth=4.5,
            inflation=2.5,
            cpi_index=100.0,
            unemployment=3.5,
            opr=3.0,
            exchange_rate=4.45,
            gov_debt_gdp=62.0,
            gov_revenue=303.0,
            gov_spending=315.0,
            trade_balance=12.0,
            fdi_inflow=55.0,
            current_account=15.0,
            fuel_price=2.05,
            min_wage=1500.0,
            avg_wage=3200.0,
            household_debt_gdp=82.0,
            epf_rate=5.5,
            poverty_rate=6.2,
            corruption_index=50.0,
            brain_drain_rate=40.0,
            property_index=100.0,
            brent_price=80.0,
            cpo_price=4000.0,
            us_fed_rate=5.25,
            global_demand=50.0,
            global_chip_demand=60.0,
        ),
        sectors=sectors,
        sentiment=SentimentState(
            b40=48.0, m40=50.0, t20=55.0, sme=50.0,
            corporate=55.0, youth=42.0, rural=48.0, investor=55.0,
        ),
        policy=PolicyState(),
        pm=PMState(),
        tycoon=TycoonState(),
        citizen=CitizenState(),
    )
    return gs
