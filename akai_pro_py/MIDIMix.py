from .base_controller import Controller
from .errors import (
    InvalidKnobError, InvalidRecArmButtonError, InvalidMuteButtonError,
    InvalidBankButtonError, InvalidButtonColorError, InvalidFaderError,
    ControllerIdentificationError
)

from mido import Message
from time import sleep


class MIDIMix(Controller):
    KnobGridMapping = [
        [18, 17, 16],
        [22, 21, 20],
        [26, 25, 24],
        [30, 29, 28],
        [48, 47, 46],
        [52, 51, 50],
        [56, 55, 54],
        [60, 59, 58]
    ]  # Mapping of the 8x3 grid of knobs
    Knobs = [
        18, 17, 16, 22, 21, 20, 26, 25, 24, 30, 29, 28,
        48, 47, 46, 52, 51, 50, 56, 55, 54, 60, 59, 58
    ]  # Mapping Knobs to their number indexed from 0

    # Mapping of faders to their number indexed from 0
    FaderMapping = [19, 23, 27, 31, 49, 53, 57, 61, 62]

    RecArmMapping = [3, 6, 9, 12, 15, 18, 21, 24]
    RecArmColors = {
        "off": 0,
        "red": 1,
        "on": 1
    }

    MuteMapping = [1, 4, 7, 10, 13, 16, 19, 22]
    MuteColors = {
        "off": 0,
        "yellow": 1,
        "on": 1
    }

    BankMapping = [26, 25]
    BankColors = {
        "off": 0,
        "yellow": 1,
        "on": 1
    }

    SoloMapping = [27]

    def __init__(self, midi_in: str = None, midi_out: str = None) -> None:
        super().__init__(midi_in, midi_out)
        self.name = "Akai MIDI Mix"  # Name of the device
        self.mutebuttons = MIDIMix.MuteButtons(self)
        self.recarmbuttons = MIDIMix.RecArmButtons(self)
        self.bankbuttons = MIDIMix.BankButtons(self)

    def product_detect(self, event) -> bool:
        try:
            if event.data[2] != 6:
                raise ControllerIdentificationError(
                    self, self.midi_in,
                    "Controller did not identify!"
                )

            if event.data[4] != 71:
                raise ControllerIdentificationError(
                    self, self.midi_in,
                    "MIDI device is not an Akai device!"
                )

            if event.data[5] != 49:
                raise ControllerIdentificationError(
                    self, self.midi_in,
                    "MIDI device is not an Akai MIDI Mix"
                )
        except (AttributeError, KeyError):
            raise ControllerIdentificationError(
                self, self.midi_in,
                "MIDI device failed to identify"
            )
        self.setup_in_progress = False
        return True

    def pre_event_dispatch(self, event) -> None:
        # Ignore if a dispatch event is not set with the on_event decorator
        if self.event_dispatch is None:
            return

        if event.type == "control_change":  # Event is a fader or knob change
            if event.control in MIDIMix.FaderMapping:
                fader = MIDIMix.Fader(
                    self,
                    MIDIMix.Fader.get_fader_id_from_number(event.control),
                    event.value
                )
                self.event_dispatch(fader)
            elif event.control in MIDIMix.Knobs:
                knob = MIDIMix.Knob(
                    self,
                    *MIDIMix.Knob.get_knob_xy_from_number(event.control),
                    event.value
                )
                self.event_dispatch(knob)

        elif event.type == "note_on" or event.type == "note_off":
            if event.note in MIDIMix.RecArmMapping:
                if event.type == "note_on":
                    button = MIDIMix.RecArmButton(
                        self,
                        MIDIMix.RecArmButton.get_button_id_from_button_num(
                            event.note
                        ),
                        True
                    )
                    self.event_dispatch(button)
                elif event.type == "note_off":
                    button = MIDIMix.RecArmButton(
                        self,
                        MIDIMix.RecArmButton.get_button_id_from_button_num(
                            event.note
                        ),
                        False
                    )
                    self.event_dispatch(button)

            elif event.note in MIDIMix.MuteMapping:
                if event.type == "note_on":
                    button = MIDIMix.MuteButton(
                        self,
                        MIDIMix.MuteButton.get_button_id_from_button_num(
                            event.note
                        ),
                        True
                    )
                    self.event_dispatch(button)
                elif event.type == "note_off":
                    button = MIDIMix.MuteButton(
                        self,
                        MIDIMix.MuteButton.get_button_id_from_button_num(
                            event.note
                        ),
                        False
                    )
                    self.event_dispatch(button)

            elif event.note in MIDIMix.BankMapping:
                if event.type == "note_on":
                    button = MIDIMix.BankButton(
                        self,
                        MIDIMix.BankButton.get_button_id_from_button_num(
                            event.note
                        ),
                        True
                    )
                    self.event_dispatch(button)
                elif event.type == "note_off":
                    button = MIDIMix.BankButton(
                        self,
                        MIDIMix.BankButton.get_button_id_from_button_num(
                            event.note
                        ),
                        False
                    )
                    self.event_dispatch(button)

            elif event.note in MIDIMix.SoloMapping:
                if event.type == "note_on":
                    button = MIDIMix.SoloButton(self, True)
                    self.event_dispatch(button)
                elif event.type == "note_off":
                    button = MIDIMix.SoloButton(self, False)
                    self.event_dispatch(button)

    def reset(self) -> None:
        for ButtonGroup in [
                MIDIMix.MuteMapping, MIDIMix.RecArmMapping, MIDIMix.BankMapping
        ]:
            for button in ButtonGroup:
                self.midi_out.send(
                    Message("note_on", note=button, velocity=0))
                sleep(0.005)

    class Fader:
        def __init__(self, controller, fader_id: int, value: int) -> None:
            self.controller = controller
            self.fader_id = fader_id
            self.value = value

        @staticmethod
        def get_fader_id_from_number(fader_num: int) -> int:
            try:
                return MIDIMix.FaderMapping.index(fader_num)
            except IndexError:
                raise InvalidFaderError(None, None, fader_num)

    class Knob:
        def __init__(self, controller, x: int, y: int, value: int):
            self.controller = controller
            self.x = x
            self.y = y
            self.value = value

        @staticmethod
        def get_knob_xy_from_number(knob_num: int) -> tuple:
            for column in MIDIMix.KnobGridMapping:
                x = MIDIMix.KnobGridMapping.index(column)
                if knob_num in column:
                    return x, MIDIMix.KnobGridMapping[x].index(knob_num)
                else:
                    continue
            raise InvalidKnobError(None, None, knob_num)

    class MuteButtons:  # All the lower buttons
        def __init__(self, controller):
            self.controller = controller

        def set_led(self, button_id, color):
            """Sets an LED on the lower buttons"""
            MIDIMix.MuteButton(self.controller, button_id).set_led(color)

    class MuteButton:  # A specific side button
        def __init__(self, controller, button_id: int, state: bool = False):
            if button_id not in MIDIMix.MuteMapping:
                # Instantly raise error if a wrong button is created
                raise InvalidMuteButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )
            self.controller = controller
            self.button_id = button_id
            self.state = state

        @staticmethod
        def get_button_id_from_button_num(button_num: int) -> int:
            try:
                return MIDIMix.MuteMapping.index(button_num)
            except IndexError:
                raise InvalidMuteButtonError(None, None, button_num)

        def set_led(self, color: int | str) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (isinstance(color, int) and color not in [0, 1])
                or (
                    not isinstance(color, int)
                    and color not in MIDIMix.MuteColors
                )
            ):
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id,
                    [0, 1] + MIDIMix.MuteColors.keys()
                )
            if not isinstance(color, int):
                color = MIDIMix.MuteColors[color]
            if self.button_id not in MIDIMix.MuteMapping:
                raise InvalidMuteButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )
            self.controller.midi_out.send(
                Message(
                    "note_on",
                    note=MIDIMix.MuteMapping[self.button_id],
                    velocity=color
                )
            )

    class RecArmButtons:  # All the lower buttons
        def __init__(self, controller) -> None:
            self.controller = controller

        def set_led(self, button_id: int, color: str | int):
            """Sets an LED on the lower buttons"""
            MIDIMix.RecArmButton(self.controller, button_id).set_led(color)

    class RecArmButton:  # A specific side button
        def __init__(
            self, controller, button_id: int, state: bool = False
        ) -> None:
            self.controller = controller
            self.button_id = button_id
            self.state = state

        @staticmethod
        def get_button_id_from_button_num(button_num: int) -> int:
            try:
                return MIDIMix.RecArmMapping.index(button_num)
            except:  # noqa: E722
                raise InvalidRecArmButtonError(None, None, button_num)

        def set_led(self, color: int | str) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (
                    isinstance(color, int)
                    and color not in [0, 1]
                ) or (
                    not isinstance(color, int)
                    and color not in MIDIMix.RecArmColors
                )
            ):
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id,
                    [0, 1] + MIDIMix.RecArmColors.keys()
                )
            if self.button_id not in MIDIMix.RecArmMapping:
                raise InvalidRecArmButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )
            if not isinstance(color, int):
                color = MIDIMix.RecArmColors[color]
            self.controller.midi_out.send(
                Message(
                    "note_on",
                    note=MIDIMix.RecArmMapping[self.button_id],
                    velocity=color
                )
            )

    class BankButtons:  # All the lower buttons
        def __init__(self, controller) -> None:
            self.controller = controller

        def set_led(self, button_id: int, color: int | str) -> None:
            """Sets an LED on the lower buttons"""
            MIDIMix.BankButton(self.controller, button_id).set_led(color)

    class BankButton:  # A specific side button
        def __init__(
            self, controller, button_id: int, state: bool = False
        ) -> None:
            self.controller = controller
            self.button_id = button_id
            self.state = state

        @staticmethod
        def get_button_id_from_button_num(button_num: int) -> int:
            try:
                return MIDIMix.BankMapping.index(button_num)
            except IndexError:
                raise InvalidBankButtonError(None, None, button_num)

        def set_led(self, color: int | str) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (
                    isinstance(color, int)
                    and color not in [0, 1]
                ) or (
                    not isinstance(color, int)
                    and color not in MIDIMix.BankColors
                )
            ):
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id,
                    [0, 1] + MIDIMix.BankColors.keys()
                )
            if not isinstance(color, int):
                color = MIDIMix.BankColors[color]
            if self.button_id not in MIDIMix.BankMapping:
                raise InvalidBankButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )
            self.controller.midi_out.send(
                Message(
                    "note_on",
                    note=MIDIMix.BankMapping[self.button_id],
                    velocity=color
                )
            )

    class SoloButton:  # The shift button
        def __init__(self, controller, state: bool = False):
            self.controller = controller
            self.state = state
