"""Main game dashboard -- adapts per mode."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Static, Button, Header, Footer
from textual.binding import Binding

from game.state import GameState
from game.engine import advance_turn, apply_event_choice, generate_year_summary
from game.modes.tycoon import tick_tycoon, get_tycoon_summary
from game.modes.citizen import tick_citizen, get_citizen_summary
from game.modes.pm import get_pm_score, get_pm_turn_policies
from ui.widgets.indicators import sparkline, color_for_value
from ui.widgets.sector_panel import render_sectors
from ui.widgets.news_feed import render_news
from ui.widgets.charts import sentiment_bar


class DashboardScreen(Screen):
    BINDINGS = [
        Binding("n", "next_turn", "Next Month", show=True),
        Binding("p", "open_policy", "Policies", show=True),
        Binding("s", "save", "Save", show=True),
        Binding("escape", "go_back", "Menu", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Container(id="dashboard-root"):
            with Horizontal(id="main-layout"):
                with Vertical(id="left-panel"):
                    yield Static("", id="date-display")
                    yield Static("", id="macro-indicators")
                    yield Static("", id="sentiment-display")
                with Vertical(id="center-panel"):
                    yield Static("", id="mode-panel")
                    yield Static("", id="active-events")
                with Vertical(id="right-panel"):
                    yield Static("", id="sector-panel")
            with Vertical(id="bottom-bar"):
                yield Static("", id="news-feed")
                with Horizontal(id="action-buttons"):
                    yield Button("Next Month [N]", id="btn-next", variant="primary")
                    yield Button("Policies [P]", id="btn-policy", variant="warning")
                    yield Button("Save [S]", id="btn-save", variant="default")
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_display()

    def _gs(self) -> GameState:
        return self.app.game_state

    def _refresh_display(self) -> None:
        gs = self._gs()
        if not gs:
            return

        m = gs.macro
        s = gs.sentiment
        h = gs.history

        mode_labels = {"pm": "Prime Minister", "tycoon": "Tycoon", "citizen": "Citizen"}
        self.query_one("#date-display", Static).update(
            f"[bold yellow]{gs.date_str}[/]  Turn {gs.turn}  "
            f"[dim]Mode: {mode_labels.get(gs.mode, gs.mode)}[/]"
        )

        gdp_color = "green" if m.gdp_growth > 3 else ("yellow" if m.gdp_growth > 0 else "red")
        inf_color = color_for_value(m.inflation, good_low=True, thresholds=(3, 5))
        unemp_color = color_for_value(m.unemployment, good_low=True, thresholds=(4, 6))
        fx_color = "green" if m.exchange_rate < 4.5 else ("yellow" if m.exchange_rate < 5.0 else "red")
        debt_color = color_for_value(m.gov_debt_gdp, good_low=True, thresholds=(60, 75))
        appr_color = color_for_value(s.overall, good_low=False, thresholds=(30, 50))

        gdp_spark = sparkline(h.get("gdp_growth", []))
        inf_spark = sparkline(h.get("inflation", []))
        unemp_spark = sparkline(h.get("unemployment", []))
        fx_spark = sparkline(h.get("exchange_rate", []))

        macro_text = (
            f"[bold]Key Indicators[/]\n"
            f"\n"
            f"  GDP Growth    [{gdp_color}]{m.gdp_growth:+.1f}%[/]  {gdp_spark}\n"
            f"  GDP           [bold]RM{m.gdp:.0f}B[/]\n"
            f"  Inflation     [{inf_color}]{m.inflation:.1f}%[/]  {inf_spark}\n"
            f"  Unemployment  [{unemp_color}]{m.unemployment:.1f}%[/]  {unemp_spark}\n"
            f"  OPR           {m.opr:.2f}%\n"
            f"  MYR/USD       [{fx_color}]{m.exchange_rate:.2f}[/]  {fx_spark}\n"
            f"  Debt/GDP      [{debt_color}]{m.gov_debt_gdp:.1f}%[/]\n"
            f"  Fuel (RON95)  RM{m.fuel_price:.2f}\n"
            f"  Avg Wage      RM{m.avg_wage:,.0f}\n"
            f"  Poverty       {m.poverty_rate:.1f}%\n"
            f"  Approval      [{appr_color}]{s.overall:.0f}%[/]\n"
        )
        self.query_one("#macro-indicators", Static).update(macro_text)

        sent_text = (
            f"[bold]Public Sentiment[/]\n\n"
            f"{sentiment_bar('B40', s.b40)}\n"
            f"{sentiment_bar('M40', s.m40)}\n"
            f"{sentiment_bar('T20', s.t20)}\n"
            f"{sentiment_bar('SMEs', s.sme)}\n"
            f"{sentiment_bar('Corporate', s.corporate)}\n"
            f"{sentiment_bar('Youth', s.youth)}\n"
            f"{sentiment_bar('Rural', s.rural)}\n"
            f"{sentiment_bar('Investors', s.investor)}\n"
        )
        self.query_one("#sentiment-display", Static).update(sent_text)

        self._refresh_mode_panel(gs)

        events_text = "[bold]Active Events[/]\n"
        if gs.active_events:
            for ae in gs.active_events[-5:]:
                events_text += f"  [cyan]■[/] {ae['name']} ({ae['remaining']}mo)\n"
        else:
            events_text += "  [dim]None[/]\n"
        self.query_one("#active-events", Static).update(events_text)

        self.query_one("#sector-panel", Static).update(render_sectors(gs))
        self.query_one("#news-feed", Static).update(render_news(gs))

    def _refresh_mode_panel(self, gs: GameState) -> None:
        if gs.mode == "pm":
            score = get_pm_score(gs)
            text = (
                f"[bold]PM Dashboard[/]\n\n"
                f"  Term Progress  {score['months_served']}/{score['months_served']+score['months_remaining']} months\n"
                f"  Avg GDP Growth {score['avg_gdp_growth']}%\n"
                f"  Policies       {score['policies_enacted']} enacted\n"
                f"  Corruption     {score['corruption_index']}\n"
                f"\n[dim]Press P for policy decisions[/]"
            )
        elif gs.mode == "tycoon":
            summary = get_tycoon_summary(gs)
            text = (
                f"[bold]Tycoon Dashboard[/]\n\n"
                f"  Capital    RM{summary['capital']:>12,.0f}\n"
                f"  Net Worth  RM{summary['net_worth']:>12,.0f}\n"
                f"  Revenue    RM{summary['total_revenue']:>12,.0f}/mo\n"
                f"  Profit     RM{summary['total_profit']:>12,.0f}/mo\n"
                f"  Loans      RM{summary['loans']:>12,.0f}\n"
                f"  Businesses {summary['businesses']}\n"
                f"\n[dim]Press P to manage businesses[/]"
            )
        elif gs.mode == "citizen":
            summary = get_citizen_summary(gs)
            text = (
                f"[bold]Citizen: {summary['career']}[/] [{summary['bracket']}]\n\n"
                f"  Income      RM{summary['income']:>10,.0f}\n"
                f"  Expenses    RM{summary['expenses']:>10,.0f}\n"
                f"  Net Monthly RM{summary['net_monthly']:>10,.0f}\n"
                f"  Savings     RM{summary['savings']:>10,.0f}\n"
                f"  EPF         RM{summary['epf']:>10,.0f}\n"
                f"  Investments RM{summary['investments']:>10,.0f}\n"
                f"  Passive Inc RM{summary['passive_income']:>10,.0f}\n"
                f"  Skill Level {summary['skill_level']}\n"
                f"\n[dim]Press P for life decisions[/]"
            )
        else:
            text = ""
        self.query_one("#mode-panel", Static).update(text)

    def action_next_turn(self) -> None:
        gs = self._gs()
        if not gs or gs.game_over:
            return

        if gs.mode == "tycoon":
            tick_tycoon(gs)
        elif gs.mode == "citizen":
            tick_citizen(gs)

        triggered = advance_turn(gs)

        if triggered:
            from ui.screens.event_screen import EventScreen
            self.app.push_screen(EventScreen(triggered), callback=self._after_events)
        else:
            self._post_turn()

    def _after_events(self, _result=None) -> None:
        self._post_turn()

    def _post_turn(self) -> None:
        gs = self._gs()
        if gs.game_over:
            from ui.screens.game_over import GameOverScreen
            self.app.push_screen(GameOverScreen())
            return
        if gs.month == 1 and gs.turn > 1:
            from ui.screens.summary_screen import SummaryScreen
            self.app.push_screen(SummaryScreen(), callback=lambda _: self._refresh_display())
        else:
            self._refresh_display()

    def action_open_policy(self) -> None:
        gs = self._gs()
        if not gs or gs.game_over:
            return
        if gs.mode == "pm":
            from ui.screens.policy_screen import PolicyScreen
            self.app.push_screen(PolicyScreen(), callback=lambda _: self._refresh_display())
        elif gs.mode == "tycoon":
            from ui.screens.tycoon_screen import TycoonActionScreen
            self.app.push_screen(TycoonActionScreen(), callback=lambda _: self._refresh_display())
        elif gs.mode == "citizen":
            from ui.screens.citizen_screen import CitizenActionScreen
            self.app.push_screen(CitizenActionScreen(), callback=lambda _: self._refresh_display())

    def action_save(self) -> None:
        self.app.save_game()
        self.notify("Game saved!")

    def action_go_back(self) -> None:
        self.app.pop_screen()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-next":
            self.action_next_turn()
        elif event.button.id == "btn-policy":
            self.action_open_policy()
        elif event.button.id == "btn-save":
            self.action_save()
