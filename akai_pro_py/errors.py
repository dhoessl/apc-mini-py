from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base_controller import Controller


class AkaiProPyError(Exception):
    def __init__(self, msg: str = "Generic Akai Pro Py Error") -> None:
        super().__init__(msg)


class ControllerError(AkaiProPyError):
    def __init__(self, msg: str = "Generic controller Error") -> None:
        super().__init__(msg)


class ControllerIdentificationError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port,
        msg: str = "Generic controller identification error"
    ) -> None:
        self.controller = controller
        self.midi_port = midi_port
        self.message = msg
        super().__init__(
            f"{controller.name} on MIDI port '{midi_port.name}': {msg}"
        )
