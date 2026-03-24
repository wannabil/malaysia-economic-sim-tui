"""Title screen and mode selection."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Center, Vertical, Horizontal
from textual.widgets import Static, Button, Label


TITLE_ART = r"""
[bold yellow]╔══════════════════════════════════════════════════════════════╗
║  ███╗   ███╗ █████╗ ██╗      █████╗ ██╗   ██╗███████╗██╗ █████╗  ║
║  ████╗ ████║██╔══██╗██║     ██╔══██╗╚██╗ ██╔╝██╔════╝██║██╔══██╗ ║
║  ██╔████╔██║███████║██║     ███████║ ╚████╔╝ ███████╗██║███████║ ║
║  ██║╚██╔╝██║██╔══██║██║     ██╔══██║  ╚██╔╝  ╚════██║██║██╔══██║ ║
║  ██║ ╚═╝ ██║██║  ██║███████╗██║  ██║   ██║   ███████║██║██║  ██║ ║
║  ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝╚═╝  ╚═╝ ║
╠══════════════════════════════════════════════════════════════╣
║           [bold white]E C O N O M I C   S I M U L A T O R[/]           ║
╚══════════════════════════════════════════════════════════════╝[/]
"""


class MainMenuScreen(Screen):

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="menu-container"):
                yield Static(TITLE_ART, id="title-art")
                yield Static(
                    "[dim]A deep economic simulation set in modern Malaysia[/]\n"
                    "[dim]Navigate policy, business, or survival in a complex economy[/]",
                    id="subtitle",
                )
                yield Static("")
                with Vertical(id="mode-buttons"):
                    yield Button(
                        "🏛  Prime Minister Mode",
                        id="btn-pm",
                        variant="primary",
                    )
                    yield Static(
                        "[dim]Steer the nation. Set tax, subsidies, trade policy.\n"
                        "Survive 5 years. Don't get voted out.[/]",
                        classes="mode-desc",
                    )
                    yield Button(
                        "💰  Tycoon Mode",
                        id="btn-tycoon",
                        variant="warning",
                    )
                    yield Static(
                        "[dim]Build a business empire across Malaysia's key sectors.\n"
                        "Navigate regulations, hire, invest, dominate.[/]",
                        classes="mode-desc",
                    )
                    yield Button(
                        "👤  Citizen Mode",
                        id="btn-citizen",
                        variant="success",
                    )
                    yield Static(
                        "[dim]Survive as a regular Malaysian. Manage salary, EPF,\n"
                        "cost of living. Climb from B40 to financial freedom.[/]",
                        classes="mode-desc",
                    )
                yield Static("")
                with Horizontal(id="bottom-buttons"):
                    yield Button("Load Save", id="btn-load", variant="default")
                    yield Button("Quit [Q]", id="btn-quit", variant="error")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-pm":
            self.app.start_game("pm")
        elif event.button.id == "btn-tycoon":
            from ui.screens.tycoon_screen import TycoonSetupScreen
            self.app.push_screen(TycoonSetupScreen())
        elif event.button.id == "btn-citizen":
            from ui.screens.citizen_screen import CitizenSetupScreen
            self.app.push_screen(CitizenSetupScreen())
        elif event.button.id == "btn-load":
            if self.app.load_game():
                from ui.screens.dashboard import DashboardScreen
                self.app.push_screen(DashboardScreen())
        elif event.button.id == "btn-quit":
            self.app.exit()
