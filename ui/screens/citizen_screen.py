"""Citizen setup and action screens."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen, ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Static, Button, Select, Input
from textual.binding import Binding

from game.state import Region
from game.data.initial_state import CAREER_OPTIONS
from game.modes.citizen import (
    setup_citizen, work_overtime, upskill, start_side_hustle,
    invest_savings, withdraw_epf, get_citizen_summary,
)


class CitizenSetupScreen(Screen):
    BINDINGS = [Binding("escape", "go_back", "Back")]

    def compose(self) -> ComposeResult:
        with Vertical(id="citizen-setup"):
            yield Static(
                "[bold yellow]Citizen Mode Setup[/]\n\n"
                "Choose your career and where you live.\n"
                "Survive the Malaysian cost of living. Build wealth.\n"
            )
            yield Static("[bold]Select Career:[/]")
            career_options = [
                (f"{name} (RM{info['income']:,}/mo, {info['bracket']})", name)
                for name, info in CAREER_OPTIONS.items()
            ]
            yield Select(career_options, id="career-select", prompt="Pick a career")

            yield Static("\n[bold]Select Region:[/]")
            region_options = [(r.value, r.value) for r in Region]
            yield Select(region_options, id="region-select", prompt="Where do you live?")

            yield Static("")
            with Horizontal():
                yield Button("Start Life", id="btn-start", variant="primary")
                yield Button("Back", id="btn-back", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-back":
            self.app.pop_screen()
        elif event.button.id == "btn-start":
            career_sel = self.query_one("#career-select", Select)
            region_sel = self.query_one("#region-select", Select)

            career = career_sel.value if career_sel.value != Select.BLANK else "Office Worker"
            region = region_sel.value if region_sel.value != Select.BLANK else "Klang Valley"

            self.app.start_game("citizen", career=career, region=region)

    def action_go_back(self) -> None:
        self.app.pop_screen()


class CitizenActionScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Back", show=True)]

    def compose(self) -> ComposeResult:
        gs = self.app.game_state
        c = gs.citizen
        summary = get_citizen_summary(gs)

        with Vertical(id="citizen-actions"):
            yield Static(
                f"[bold yellow]Life Decisions[/]\n"
                f"Career: {c.career} | Bracket: {c.bracket} | Region: {c.region}\n"
                f"Savings: RM{summary['savings']:,.0f} | EPF: RM{summary['epf']:,.0f}\n"
            )

            yield Static("[bold]Actions:[/]")
            with Vertical(classes="citizen-action-list"):
                yield Button("Work Overtime (+15% income, -1 skill)", id="btn-overtime", variant="primary")
                yield Button("Upskill (RM500, +3 skill)", id="btn-upskill", variant="warning")
                yield Button("Start Side Hustle (RM1,000)", id="btn-hustle", variant="warning")
                yield Button("Invest RM5,000 (ASB/Stocks)", id="btn-invest", variant="success")
                yield Button("Withdraw EPF RM5,000", id="btn-epf", variant="error")
                yield Button("Done", id="btn-done", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        gs = self.app.game_state
        btn = event.button.id

        if btn == "btn-done":
            self.dismiss()
        elif btn == "btn-overtime":
            work_overtime(gs)
            self.notify("Working overtime this month")
            self.dismiss()
        elif btn == "btn-upskill":
            if gs.citizen.savings >= 500:
                upskill(gs)
                self.notify("Enrolled in course! Skill +3")
            else:
                self.notify("Not enough savings!", severity="error")
            self.dismiss()
        elif btn == "btn-hustle":
            if gs.citizen.savings >= 1000:
                start_side_hustle(gs)
                self.notify("Side hustle started!")
            else:
                self.notify("Not enough savings!", severity="error")
            self.dismiss()
        elif btn == "btn-invest":
            if invest_savings(gs, 5000):
                self.notify("Invested RM5,000!")
            else:
                self.notify("Not enough savings!", severity="error")
            self.dismiss()
        elif btn == "btn-epf":
            if withdraw_epf(gs, 5000):
                self.notify("Withdrew RM5,000 from EPF")
            else:
                self.notify("Insufficient EPF balance!", severity="error")
            self.dismiss()
