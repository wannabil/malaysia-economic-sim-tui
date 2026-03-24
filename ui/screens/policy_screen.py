"""PM policy decision screen."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Static, Button
from textual.binding import Binding

from game.modes.pm import get_pm_turn_policies, enact_policy
from game.data.policies_data import PolicyDecision


class PolicyScreen(ModalScreen[None]):
    BINDINGS = [Binding("escape", "dismiss", "Back", show=True)]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._policies: list[PolicyDecision] = []
        self._selected_policy: PolicyDecision | None = None

    def compose(self) -> ComposeResult:
        gs = self.app.game_state
        self._policies = get_pm_turn_policies(gs)

        with Vertical(id="policy-container"):
            yield Static("[bold yellow]Policy Decisions[/]\nChoose a policy to consider:\n", id="policy-header")

            if not self._policies:
                yield Static("[dim]No policies available this month. All on cooldown.[/]")
                yield Button("Back", id="btn-back", variant="default")
                return

            for i, pol in enumerate(self._policies):
                with Vertical(classes="policy-card"):
                    yield Static(
                        f"[bold]{i+1}. {pol.name}[/] [{pol.category}]\n"
                        f"[dim]{pol.description}[/]",
                        id=f"pol-desc-{i}",
                    )
                    with Horizontal(classes="policy-options"):
                        for j, opt in enumerate(pol.options):
                            yield Button(
                                f"{opt.label}",
                                id=f"pol-{i}-opt-{j}",
                                variant="primary" if j == 0 else ("warning" if j == 1 else "error"),
                                classes="policy-btn",
                            )
                    yield Static(f"[dim italic]{self._option_details(pol)}[/]", classes="policy-detail")

            yield Static("")
            yield Button("Skip (No Policy)", id="btn-skip", variant="default")

    def _option_details(self, pol: PolicyDecision) -> str:
        parts = []
        for opt in pol.options:
            effects_str = ", ".join(f"{k}: {v:+.1f}" if isinstance(v, float) else f"{k}: {v}" for k, v in opt.effects.items())
            delay = f" (delayed {opt.delay_months}mo)" if opt.delay_months else ""
            parts.append(f"  {opt.label}: {effects_str}{delay}")
        return "\n".join(parts)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id
        if btn_id == "btn-back" or btn_id == "btn-skip":
            self.dismiss()
            return

        if btn_id and btn_id.startswith("pol-"):
            parts = btn_id.split("-")
            pol_idx = int(parts[1])
            opt_idx = int(parts[3])

            if 0 <= pol_idx < len(self._policies):
                pol = self._policies[pol_idx]
                enact_policy(self.app.game_state, pol.id, opt_idx)
                self.notify(f"Enacted: {pol.name} - {pol.options[opt_idx].label}")
                self.dismiss()
