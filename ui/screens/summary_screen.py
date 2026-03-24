"""Yearly summary screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical
from textual.widgets import Static, Button
from textual.binding import Binding

from game.engine import generate_year_summary
from ui.widgets.charts import sentiment_bar


class SummaryScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Continue", show=True)]

    def compose(self) -> ComposeResult:
        gs = self.app.game_state
        summary = generate_year_summary(gs)
        s = gs.sentiment

        with Vertical(id="summary-container"):
            if not summary:
                yield Static("[bold]Year Summary[/]\n\nNo data available yet.")
                yield Button("Continue", id="btn-continue", variant="primary")
                return

            gdp_color = "green" if summary["gdp_growth_avg"] > 3 else ("yellow" if summary["gdp_growth_avg"] > 0 else "red")
            inf_color = "green" if summary["inflation_avg"] < 3 else ("yellow" if summary["inflation_avg"] < 5 else "red")
            unemp_color = "green" if summary["unemployment_avg"] < 4 else ("yellow" if summary["unemployment_avg"] < 6 else "red")
            debt_color = "green" if summary["debt_gdp"] < 60 else ("yellow" if summary["debt_gdp"] < 75 else "red")

            text = (
                f"[bold yellow]═══ Year {summary['year']} Summary ═══[/]\n\n"
                f"[bold]Economic Performance[/]\n"
                f"  GDP Growth (avg)  [{gdp_color}]{summary['gdp_growth_avg']:+.1f}%[/]\n"
                f"  Inflation (avg)   [{inf_color}]{summary['inflation_avg']:.1f}%[/]\n"
                f"  Unemployment      [{unemp_color}]{summary['unemployment_avg']:.1f}%[/]\n"
                f"  MYR/USD           {summary['exchange_rate']:.2f}\n"
                f"  Debt/GDP          [{debt_color}]{summary['debt_gdp']:.1f}%[/]\n"
                f"  Events            {summary['events_count']} notable events\n"
                f"\n[bold]Public Approval: {summary['approval']:.0f}%[/]\n\n"
                f"{sentiment_bar('B40', s.b40)}\n"
                f"{sentiment_bar('M40', s.m40)}\n"
                f"{sentiment_bar('T20', s.t20)}\n"
                f"{sentiment_bar('Youth', s.youth)}\n"
                f"{sentiment_bar('Investors', s.investor)}\n"
            )
            yield Static(text)
            yield Static("")
            yield Button("Continue to Next Year", id="btn-continue", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-continue":
            self.dismiss()
