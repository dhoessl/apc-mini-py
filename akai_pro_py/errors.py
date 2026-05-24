from __future__ import annotations
from typing import TYPE_CHECKING
from mido.backends.rtmidi import Input, Output

if TYPE_CHECKING:
    from .base_controller import Controller


class AkaiProPyError(Exception):
    def __init__(self, msg: str = "Generic Akai Pro Py Error") -> None:
        super().__init__(msg)


class ControllerError(AkaiProPyError):
    def __init__(
        self, controller: Controller = None, midi_port: Input | Output = None,
        msg: str = "Generic controller Error"
    ) -> None:
        self.controller = controller
        self.midi_port = midi_port
        self.message = msg
        super().__init__(msg)


class ControllerIdentificationError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        err_msg: str = "Generic controller identification error"
    ) -> None:
        super().__init__(
            controller, midi_port,
            f"{controller.name} on MIDI port '{midi_port.name}': {err_msg}"
        )


class InvalidButtonError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int, button_name: str = "Generic Button"
    ) -> None:
        self.button_id = button_id
        super().__init__(
            controller, midi_port,
            f"{button_name} {button_id} does not exist on controller "
            f"{controller.name} on MIDI port {midi_port.name}"
        )


class InvalidKnobError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        knob: tuple | int
    ) -> None:
        self.x, self.y = knob if isinstance(knob, tuple) else (None, None)
        self.button_id = knob if not isinstance(knob, tuple) else None
        if isinstance(knob, tuple):
            output = f"{self.x},{self.y} "
        else:
            output = f"{self.button_id} "
        super().__init__(controller, midi_port, output, "Knob")


class InvalidRecArmButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int
    ) -> None:
        super().__init__(controller, midi_port, button_id, "Record Arm")


class InvalidMuteButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int
    ) -> None:
        super().__init__(controller, midi_port, button_id, "Mute Button")


class InvalidBankButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int
    ) -> None:
        super().__init__(controller, midi_port, button_id, "Bank Button")


class InvalidFaderError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        fader_id: int
    ) -> None:
        self.fader_id = fader_id
        super().__init__(
            controller, midi_port,
            f"Fader {fader_id} does not exist on controller {controller.name} "
            f"on MIDI port {midi_port.name}"
        )


class InvalidGridButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button: tuple | int
    ) -> None:
        self.x, self.y = button if isinstance(button, tuple) else (None, None)
        self.button_id = button if not isinstance(button, tuple) else None
        if isinstance(button, tuple):
            output = f"{self.x},{self.y} "
        else:
            output = f"{self.button_id} "
        super().__init__(controller, midi_port, output, "Grid Button")


class InvalidLowerButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int
    ) -> None:
        super().__init__(controller, midi_port, button_id, "Lower Button")


class InvalidSideButtonError(InvalidButtonError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int
    ) -> None:
        super().__init__(controller, midi_port, button_id, "Side Button")


class InvalidButtonColorError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int | tuple, allowed_colors: list
    ) -> None:
        if isinstance(button_id, tuple):
            self.x, self.y = button_id
            self.button_id = None
        else:
            self.x, self.y = (None, None)
            self.button_id = button_id
        self.allowed_colors = allowed_colors
        allowed_color_str = ", ".join(allowed_colors)
        super().__init__(
            controller, midi_port,
            f"Invalid Button color for Button {button_id} on controller "
            f"{controller.name} on MIDI Port {midi_port.name}. "
            f"Allowed: {allowed_color_str}"
        )


class InvalidButtonEffectError(ControllerError):
    def __init__(
        self, controller: Controller, midi_port: Input | Output,
        button_id: int | tuple, allowed_effects: list
    ) -> None:
        if isinstance(button_id, tuple):
            self.x, self.y = button_id
            self.button_id = None
        else:
            self.x, self.y = (None, None)
            self.button_id = button_id
        self.allowed_effects = allowed_effects
        allowed_effect_str = ", ".join(allowed_effects)
        super().__init__(
            controller, midi_port,
            f"Invalid Button effect for button {button_id} on controller "
            f"{controller.name} on MIDI port {midi_port.name}. "
            f"Allowed: {allowed_effect_str}"
        )
