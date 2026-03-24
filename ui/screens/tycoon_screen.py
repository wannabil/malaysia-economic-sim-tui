"""Tycoon setup and action screens."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen, ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Static, Button, Input, Select
from textual.binding import Binding

from game.state import SectorID, Region
from game.modes.tycoon import (
    start_business, invest_in_business, hire_workers, take_loan,
    STARTUP_COSTS, get_tycoon_summary,
)


class TycoonSetupScreen(Screen):
    BINDINGS = [Binding("escape", "go_back", "Back")]

    def compose(self) -> ComposeResult:
        with Vertical(id="tycoon-setup"):
            yield Static(
                "[bold yellow]Tycoon Mode Setup[/]\n\n"
                "Choose your starting sector and region.\n"
                "You begin with RM500,000 capital.\n"
            )
            yield Static("[bold]Select Sector:[/]")
            sector_options = [(f"{sid.value} (RM{STARTUP_COSTS.get(sid, 200000):,})", sid.value) for sid in SectorID]
            yield Select(sector_options, id="sector-select", prompt="Pick a sector")

            yield Static("\n[bold]Select Region:[/]")
            region_options = [(r.value, r.value) for r in Region]
            yield Select(region_options, id="region-select", prompt="Pick a region")

            yield Static("\n[bold]Company Name:[/]")
            yield Input(placeholder="Enter company name", id="company-name")

            yield Static("")
            with Horizontal():
                yield Button("Start Game", id="btn-start", variant="primary")
                yield Button("Back", id="btn-back", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-back":
            self.app.pop_screen()
        elif event.button.id == "btn-start":
            sector_sel = self.query_one("#sector-select", Select)
            region_sel = self.query_one("#region-select", Select)
            name_input = self.query_one("#company-name", Input)

            sector = sector_sel.value if sector_sel.value != Select.BLANK else SectorID.TECH.value
            region = region_sel.value if region_sel.value != Select.BLANK else Region.KLANG_VALLEY.value
            name = name_input.value or "My Company Sdn Bhd"

            self.app.start_game("tycoon", sector=sector, region=region, name=name)

    def action_go_back(self) -> None:
        self.app.pop_screen()


class TycoonActionScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Back", show=True)]

    def compose(self) -> ComposeResult:
        gs = self.app.game_state
        t = gs.tycoon

        with Vertical(id="tycoon-actions"):
            yield Static("[bold yellow]Business Management[/]\n")

            if t.businesses:
                for i, biz in enumerate(t.businesses):
                    profit_color = "green" if biz.profit > 0 else "red"
                    yield Static(
                        f"[bold]{i+1}. {biz.name}[/] ({biz.sector}, {biz.region})\n"
                        f"   Investment: RM{biz.investment:,.0f}  Employees: {biz.employees}\n"
                        f"   Revenue: RM{biz.revenue:,.0f}  "
                        f"Profit: [{profit_color}]RM{biz.profit:,.0f}[/]",
                        id=f"biz-{i}",
                    )
                    with Horizontal(classes="biz-actions"):
                        yield Button(f"Invest RM50K", id=f"invest-{i}", variant="primary")
                        yield Button(f"Hire +5", id=f"hire-{i}", variant="success")
            else:
                yield Static("[dim]No businesses yet[/]")

            yield Static(f"\n[bold]Capital: RM{t.capital:,.0f}[/]")
            yield Static("")

            with Horizontal():
                yield Button("New Business", id="btn-new-biz", variant="warning")
                yield Button("Take Loan RM100K", id="btn-loan", variant="error")
                yield Button("Done", id="btn-done", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        gs = self.app.game_state
        btn_id = event.button.id

        if btn_id == "btn-done":
            self.dismiss()
        elif btn_id == "btn-loan":
            take_loan(gs, 100_000)
            self.notify("Borrowed RM100,000")
            self.dismiss()
        elif btn_id == "btn-new-biz":
            self.dismiss()
            self.app.push_screen(TycoonNewBizScreen())
        elif btn_id and btn_id.startswith("invest-"):
            idx = int(btn_id.split("-")[1])
            if invest_in_business(gs, idx, 50_000):
                self.notify("Invested RM50,000")
            else:
                self.notify("Not enough capital!", severity="error")
            self.dismiss()
        elif btn_id and btn_id.startswith("hire-"):
            idx = int(btn_id.split("-")[1])
            hire_workers(gs, idx, 5)
            self.notify("Hired 5 workers")
            self.dismiss()


class TycoonNewBizScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Back")]

    def compose(self) -> ComposeResult:
        with Vertical(id="new-biz"):
            yield Static("[bold]Start New Business[/]\n")
            sector_options = [(f"{sid.value} (RM{STARTUP_COSTS.get(sid, 200000):,})", sid.value) for sid in SectorID]
            yield Select(sector_options, id="new-sector", prompt="Sector")
            region_options = [(r.value, r.value) for r in Region]
            yield Select(region_options, id="new-region", prompt="Region")
            yield Input(placeholder="Business name", id="new-name")
            yield Static("")
            with Horizontal():
                yield Button("Create", id="btn-create", variant="primary")
                yield Button("Cancel", id="btn-cancel", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-cancel":
            self.dismiss()
        elif event.button.id == "btn-create":
            gs = self.app.game_state
            sector = self.query_one("#new-sector", Select).value
            region = self.query_one("#new-region", Select).value
            name = self.query_one("#new-name", Input).value or "Branch Office"
            if sector == Select.BLANK:
                self.notify("Pick a sector", severity="error")
                return
            if region == Select.BLANK:
                region = "Klang Valley"
            if start_business(gs, sector, region, name):
                self.notify(f"Started {name}!")
                self.dismiss()
            else:
                self.notify("Not enough capital!", severity="error")
