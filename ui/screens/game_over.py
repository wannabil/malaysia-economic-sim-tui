"""Win/Lose game over screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Vertical, Center
from textual.widgets import Static, Button
from textual.binding import Binding

from game.modes.pm import get_pm_score
from game.modes.tycoon import get_tycoon_summary
from game.modes.citizen import get_citizen_summary


class GameOverScreen(Screen):
    BINDINGS = [Binding("escape", "go_menu", "Menu")]

    def compose(self) -> ComposeResult:
        gs = self.app.game_state

        if gs.victory:
            header = "[bold green]═══ VICTORY ═══[/]"
        else:
            header = "[bold red]═══ GAME OVER ═══[/]"

        with Center():
            with Vertical(id="gameover-container"):
                yield Static(header, id="gameover-header")
                yield Static(f"\n{gs.game_over_reason}\n")
                yield Static(self._stats_text(gs))
                yield Static("")
                with Vertical():
                    yield Button("New Game", id="btn-new", variant="primary")
                    yield Button("Quit", id="btn-quit", variant="error")

    def _stats_text(self, gs) -> str:
        lines = [
            f"[bold]Final Statistics[/]  ({gs.date_str}, Turn {gs.turn})\n",
            f"  GDP:          RM{gs.macro.gdp:.0f}B",
            f"  GDP Growth:   {gs.macro.gdp_growth:+.1f}%",
            f"  Inflation:    {gs.macro.inflation:.1f}%",
            f"  Unemployment: {gs.macro.unemployment:.1f}%",
            f"  MYR/USD:      {gs.macro.exchange_rate:.2f}",
            f"  Debt/GDP:     {gs.macro.gov_debt_gdp:.1f}%",
            f"  Approval:     {gs.sentiment.overall:.0f}%",
        ]

        if gs.mode == "pm":
            score = get_pm_score(gs)
            lines += [
                f"\n[bold]PM Record[/]",
                f"  Months Served:    {score['months_served']}",
                f"  Avg GDP Growth:   {score['avg_gdp_growth']}%",
                f"  Policies Enacted: {score['policies_enacted']}",
            ]
        elif gs.mode == "tycoon":
            summary = get_tycoon_summary(gs)
            lines += [
                f"\n[bold]Tycoon Record[/]",
                f"  Net Worth:  RM{summary['net_worth']:,.0f}",
                f"  Businesses: {summary['businesses']}",
                f"  Revenue:    RM{summary['total_revenue']:,.0f}/mo",
            ]
        elif gs.mode == "citizen":
            summary = get_citizen_summary(gs)
            lines += [
                f"\n[bold]Citizen Record[/]",
                f"  Bracket:     {summary['bracket']}",
                f"  Income:      RM{summary['income']:,.0f}",
                f"  Savings:     RM{summary['savings']:,.0f}",
                f"  EPF:         RM{summary['epf']:,.0f}",
                f"  Investments: RM{summary['investments']:,.0f}",
            ]

        return "\n".join(lines)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-new":
            self.app.game_state = None
            self.app.pop_screen()
            self.app.pop_screen()
        elif event.button.id == "btn-quit":
            self.app.exit()

    def action_go_menu(self) -> None:
        self.app.game_state = None
        self.app.pop_screen()
        self.app.pop_screen()
