from .base_controller import Controller
from .errors import (
    InvalidButtonColorError, InvalidFaderError,
    ControllerIdentificationError, InvalidGridButtonError,
    InvalidButtonEffectError, InvalidLowerButtonError, InvalidSideButtonError
)

from mido import Message
from time import sleep


class APCMinimkii(Controller):
    GridMapping = [
        [0, 8, 16, 24, 32, 40, 48, 56],
        [1, 9, 17, 25, 33, 41, 49, 57],
        [2, 10, 18, 26, 34, 42, 50, 58],
        [3, 11, 19, 27, 35, 43, 51, 59],
        [4, 12, 20, 28, 36, 44, 52, 60],
        [5, 13, 21, 29, 37, 45, 53, 61],
        [6, 14, 22, 30, 38, 46, 54, 62],
        [7, 15, 23, 31, 39, 47, 55, 63]
    ]  # The mapping of an XY coordinate to the MIDI note for the button grid

    GridColors = {
        "off": 0,
        "white": 3,
        "red": 5,
        "orange": 9,
        "yellow": 13,
        "green": 17,
        "lime": 21,
        "lime2": 25,
        "aqua green": 29,
        "cyan": 33,
        "sky blue": 36,
        "blue": 37,
        "blue2": 41,
        "blue3": 45,
        "magenta": 53,
        "pink": 57,
        "vivid green": 73
    }  # Dict of all available colors for the grid

    GridEffects = {
        "brightness_10": 0,
        "brightness_25": 1,
        "brightness_50": 2,
        "brightness_65": 3,
        "brightness_75": 4,
        "brightness_90": 5,
        "brightness_100": 6,
        "bright": 6,
        "dimm": 2,
        "pulse_1_16": 7,
        "pulse_1_8": 8,
        "pulse_1_4": 9,
        "pulse_1_2": 10,
        "pulse": 10,
        "blink_1_24": 11,
        "blink_1_16": 12,
        "blink_1_8": 13,
        "blink_1_4": 14,
        "blink_1_2": 15,
        "blink": 15
    }  # Channel Values for color effects on the grid

    # Mapping of faders to their number indexed from 0
    FaderMapping = [48, 49, 50, 51, 52, 53, 54, 55, 56]

    # Mapping of side buttons from top to bottom, indexed from 0
    SideButtonMapping = [112, 113, 114, 115, 116, 117, 118, 119]

    SideButtonColors = {
        "on": 1,
        "off": 0,
        "green": 1,
        "green_blinking": 2
    }  # Dict of all colors for the side buttons

    # Mapping of lower buttons from left to right, indexed from 0
    LowerButtonMapping = [100, 101, 102, 103, 104, 105, 106, 107]

    LowerButtonColors = {
        "on": 1,
        "off": 0,
        "red": 1,
        "red_blinking": 2
    }  # Dict of all colors for the lower buttons

    ShiftButtonMapping = [122]

    def __init__(self, midi_in: str = None, midi_out: str = None) -> None:
        super().__init__(midi_in, midi_out)
        self.name = "Akai APC Mini MK 2"  # Name of the device
        self.gridbuttons = APCMinimkii.GridButtons(self)
        self.sidebuttons = APCMinimkii.SideButtons(self)
        self.lowerbuttons = APCMinimkii.LowerButtons(self)

    def reset(self, fast: bool = False) -> None:
        """Turns off all LEDs"""
        # Build range
        all_leds = [int(x) for x in range(64)] \
            + APCMinimkii.SideButtonMapping \
            + APCMinimkii.LowerButtonMapping
        for i in all_leds:
            self.midi_out.send(
                Message("note_on", note=i, velocity=0)
            )
            if not fast:
                sleep(0.005)

    def product_detect(self, event) -> bool:
        try:
            if event.data[2] != 6:
                raise ControllerIdentificationError(
                    self, self.midi_in, "Controller did not identify!"
                )

            if event.data[4] != 71:
                raise ControllerIdentificationError(
                    self, self.midi_in, "MIDI device is not an Akai device!"
                )

            if event.data[5] != 79:
                raise ControllerIdentificationError(
                    self, self.midi_in, "MIDI device is not an Akai APC Mini"
                )
        except (AttributeError, IndexError):
            raise ControllerIdentificationError(
                self, self.midi_in, "MIDI device failed to identify"
            )
        self.setup_in_progress = False
        return True

    def pre_event_dispatch(self, event):
        if self.event_dispatch is None:
            # Ignore if a dispatch event is not set with the on_event decorator
            return

        if event.type == "control_change":  # Event is a fader change
            fader = APCMinimkii.Fader(
                self,
                APCMinimkii.Fader.get_fader_id_from_number(event.control),
                event.value
            )
            self.event_dispatch(fader)

        elif event.type == "note_on" or event.type == "note_off":
            # Event is a button press
            state = True
            if event.note in range(64):  # Button grid
                if event.type == 'note_off':
                    state = False
                button = APCMinimkii.GridButton(
                    self,
                    *APCMinimkii.GridButton.get_xy_from_button_num(event.note),
                    state
                )
                self.event_dispatch(button)

            elif event.note in APCMinimkii.SideButtonMapping:  # Side buttons
                if event.type == 'note_off':
                    state = False
                button = APCMinimkii.SideButton(
                    self,
                    APCMinimkii.SideButton.get_button_id_from_button_num(event.note),  # noqa: E501
                    state
                )
                self.event_dispatch(button)

            elif event.note in APCMinimkii.LowerButtonMapping:  # Lower buttons
                if event.type == 'note_off':
                    state = False
                button = APCMinimkii.LowerButton(
                    self,
                    APCMinimkii.LowerButton.get_button_id_from_button_num(event.note),  # noqa: E501
                    state
                )
                self.event_dispatch(button)

            elif event.note in APCMinimkii.ShiftButtonMapping:
                if event.type == 'note_off':
                    state = False
                button = APCMinimkii.ShiftButton(self, state)
                self.event_dispatch(button)

    class GridButtons:
        def __init__(self, controller) -> None:
            self.controller = controller

        def set_led(self, x, y, color, effect) -> None:
            """Sets an LED on the button grid"""
            APCMinimkii.GridButton(self.controller, x, y)\
                .set_led(color, effect)

        def reset_led(self, x, y):
            """ Turns of an LED on the button grid """
            APCMinimkii.GridButton(self.controller, x, y)\
                .set_led(0, 0)

        def reset_all_leds(self):
            for button in range(64):
                self.controller.midi_out.send(
                    Message("note_on", note=button, velocity=0)
                )

    class GridButton:
        def __init__(
            self, controller, x: int, y: int, state: bool = False
        ) -> None:
            self.controller = controller
            self.x = x
            self.y = y
            self.state = state

        @staticmethod
        def get_xy_from_button_num(button_num) -> tuple:
            for column in APCMinimkii.GridMapping:
                x = APCMinimkii.GridMapping.index(column)
                if button_num in column:
                    return x, APCMinimkii.GridMapping[x].index(button_num)
                else:
                    continue
            raise InvalidGridButtonError(None, None, button_num)

        def set_led(self, color, effect) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (
                    not isinstance(color, int)
                    and color not in APCMinimkii.GridColors
                ) or (
                    isinstance(color, int)
                    and color not in range(128)
                )
            ):
                # Raise Error if Color is not in suppported range or dict
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    (self.x, self.y),
                    ["0-127"] + APCMinimkii.GridColors.keys()
                )
            if (
                (
                    not isinstance(effect, int)
                    and effect not in APCMinimkii.GridEffects
                ) or (
                    isinstance(effect, int)
                    and effect not in range(16)
                )
            ):
                # Raise Error if Effect is not in supported dict or range
                raise InvalidButtonEffectError(
                    self.controller,
                    self.controller.midi_in,
                    (self.x, self.y),
                    ["0-15"] + APCMinimkii.GridEffects.keys()
                )
            if not isinstance(color, int):
                # Set color from dict
                color = APCMinimkii.GridColors[color]
            if not isinstance(effect, int):
                # Set effect from dict
                effect = APCMinimkii.GridEffects[effect]
            try:
                self.controller.midi_out.send(
                    Message(
                        "note_on",
                        note=APCMinimkii.GridMapping[self.x][self.y],
                        velocity=color,
                        channel=effect
                    )
                )
            except IndexError:
                raise InvalidGridButtonError(
                    self.controller,
                    self.controller.midi_in,
                    (self.x, self.y)
                )

    class Fader:
        """ Class to describe a singel fader """
        def __init__(self, controller, fader_id: int, value: int) -> None:
            self.controller = controller
            self.fader_id = fader_id
            self.value = value

        @staticmethod
        def get_fader_id_from_number(fader_num: int) -> int:
            try:
                return APCMinimkii.FaderMapping.index(fader_num)
            except IndexError:
                raise InvalidFaderError(None, None, fader_num)

    class SideButtons:
        def __init__(self, controller) -> None:
            self.controller = controller

        def set_led(self, button_id: int, color: int | str) -> None:
            """Sets an LED on the side buttons"""
            APCMinimkii.SideButton(self.controller, button_id).set_led(color)

        def reset_led(self, button_id: int) -> None:
            """Turns of an LED on the side buttons"""
            APCMinimkii.SideButton(self.controller, button_id).set_led(0)

        def reset_all_leds(self) -> None:
            """Turns of all LEDs on the side buttons"""
            for button in range(len(APCMinimkii.SideButtonMapping)):
                self.reset_led(button)

    class SideButton:
        """ Class to describe a single button """
        def __init__(
            self, controller, button_id: int, state: bool = False
        ) -> None:
            self.controller = controller
            self.button_id = button_id
            self.state = state

        @staticmethod
        def get_button_id_from_button_num(button_num: int) -> int:
            return APCMinimkii.SideButtonMapping.index(button_num)

        def set_led(self, color: int | str) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (
                    not isinstance(color, int)
                    and color not in APCMinimkii.SideButtonColors
                ) or (
                    isinstance(color, int)
                    and color not in range(128)
                )
            ):
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id,
                    ["0-127"] + APCMinimkii.SideButtonColors.keys()
                )
            if not isinstance(color, int):
                color = APCMinimkii.SideButtonColors[color]
            try:
                self.controller.midi_out.send(
                    Message(
                        "note_on",
                        note=APCMinimkii.SideButtonMapping[self.button_id],
                        velocity=color
                    )
                )
            except IndexError:
                raise InvalidSideButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )

    class LowerButtons:
        """ Class to describe all lower buttons """
        def __init__(self, controller) -> None:
            self.controller = controller

        def set_led(self, button_id: int, color: int | str) -> None:
            """Sets an LED on the lower buttons"""
            APCMinimkii.LowerButton(self.controller, button_id).set_led(color)

        def reset_led(self, button_id: int) -> None:
            """Turns of an LED on the lower buttons"""
            APCMinimkii.LowerButton(self.controller, button_id).set_led(0)

        def reset_all_leds(self) -> None:
            """Turns of all LEDs on the lower buttons"""
            for button in range(len(APCMinimkii.LowerButtonMapping)):
                self.reset_led(button)

    class LowerButton:
        """ Class to describe a lower button """
        def __init__(
            self, controller, button_id: int, state: bool = False
        ) -> None:
            self.controller = controller
            self.button_id = button_id
            self.state = state

        @staticmethod
        def get_button_id_from_button_num(button_num: int) -> int:
            try:
                return APCMinimkii.LowerButtonMapping.index(button_num)
            except IndexError:
                raise InvalidLowerButtonError(None, None, button_num)

        def set_led(self, color: int | str) -> None:
            """Sets this specific button's LED to be the color given"""
            if (
                (
                    not isinstance(color, int)
                    and color not in APCMinimkii.LowerButtonColors
                ) or (
                    isinstance(color, int)
                    and color not in range(128)
                )
            ):
                raise InvalidButtonColorError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id,
                    ["0-127"] + APCMinimkii.LowerButtonColors.keys()
                )
            if not isinstance(color, int):
                color = APCMinimkii.LowerButtonColors[color]
            try:
                self.controller.midi_out.send(
                    Message(
                        "note_on",
                        note=APCMinimkii.LowerButtonMapping[self.button_id],  # noqa: E501
                        velocity=color
                    )
                )
            except IndexError:
                raise InvalidLowerButtonError(
                    self.controller,
                    self.controller.midi_in,
                    self.button_id
                )

    class ShiftButton:
        def __init__(self, controller, state: bool = False) -> None:
            self.controller = controller
            self.state = state
