"""Event notification modal."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Static, Button
from textual.binding import Binding

from game.data.events_data import GameEvent
from game.engine import apply_event_choice


CATEGORY_EMOJI = {
    "global": "🌍",
    "domestic": "🇲🇾",
    "political": "🏛",
    "climate": "🌊",
}


class EventScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Continue", show=True)]

    def __init__(self, events: list[GameEvent], **kwargs) -> None:
        super().__init__(**kwargs)
        self._events = events
        self._current = 0

    def compose(self) -> ComposeResult:
        with Vertical(id="event-container"):
            yield Static("", id="event-content")
            with Horizontal(id="event-choices"):
                pass
            yield Button("Continue", id="btn-continue", variant="primary")

    def on_mount(self) -> None:
        self._show_event()

    def _show_event(self) -> None:
        if self._current >= len(self._events):
            self.dismiss()
            return

        ev = self._events[self._current]
        emoji = CATEGORY_EMOJI.get(ev.category, "📰")

        effects_str = ""
        for k, v in ev.effects.items():
            if isinstance(v, (int, float)):
                effects_str += f"  {k}: {v:+.1f}\n"

        content = (
            f"{emoji} [bold red]EVENT: {ev.name}[/]\n"
            f"[dim]{ev.category.upper()} | Duration: {ev.duration} months[/]\n\n"
            f"{ev.description}\n\n"
            f"[bold]Effects:[/]\n{effects_str}"
        )
        self.query_one("#event-content", Static).update(content)

        choices_container = self.query_one("#event-choices", Horizontal)
        choices_container.remove_children()

        if ev.choices:
            for i, choice in enumerate(ev.choices):
                btn = Button(
                    choice.label,
                    id=f"choice-{i}",
                    variant="primary" if i == 0 else ("warning" if i == 1 else "error"),
                )
                choices_container.mount(btn)
            try:
                self.query_one("#btn-continue").display = False
            except Exception:
                pass
        else:
            try:
                self.query_one("#btn-continue").display = True
            except Exception:
                pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id
        ev = self._events[self._current] if self._current < len(self._events) else None

        if btn_id and btn_id.startswith("choice-") and ev:
            idx = int(btn_id.split("-")[1])
            apply_event_choice(self.app.game_state, ev, idx)
            self._advance()
        elif btn_id == "btn-continue" and ev:
            apply_event_choice(self.app.game_state, ev, None)
            self._advance()

    def _advance(self) -> None:
        self._current += 1
        if self._current >= len(self._events):
            self.dismiss()
        else:
            self._show_event()
