"""Main Textual application shell."""

from __future__ import annotations

from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Static

from game.state import GameState
from game.data.initial_state import create_initial_state


class MalaysiaEconApp(App):
    CSS_PATH = "styles/game.tcss"
    TITLE = "Malaysia Economic Simulation"
    BINDINGS = [
        Binding("q", "quit", "Quit", show=True, priority=True),
    ]

    game_state: GameState | None = None

    def compose(self) -> ComposeResult:
        yield Static("")

    def on_mount(self) -> None:
        from ui.screens.main_menu import MainMenuScreen
        self.push_screen(MainMenuScreen())

    def start_game(self, mode: str, **kwargs) -> None:
        from ui.screens.dashboard import DashboardScreen
        self.game_state = create_initial_state(mode)

        if mode == "tycoon" and "sector" in kwargs:
            from game.modes.tycoon import start_business
            self.game_state.tycoon.capital = 500_000
            start_business(self.game_state, kwargs["sector"], kwargs.get("region", "Klang Valley"), kwargs.get("name", "My Company"))
        elif mode == "citizen" and "career" in kwargs:
            from game.modes.citizen import setup_citizen
            setup_citizen(self.game_state, kwargs["career"], kwargs.get("region", "Klang Valley"))

        self.push_screen(DashboardScreen())

    def save_game(self) -> None:
        if self.game_state:
            save_path = Path("savegame.json")
            save_path.write_text(self.game_state.to_json())

    def load_game(self) -> bool:
        save_path = Path("savegame.json")
        if save_path.exists():
            self.game_state = GameState.from_json(save_path.read_text())
            return True
        return False
