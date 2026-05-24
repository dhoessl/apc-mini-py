import mido
import asyncio

from .errors import AkaiProPyError, ControllerIdentificationError


class Controller:
    def __init__(self, midi_in=None, midi_out=None) -> None:
        """Creates a default Controller """
        self.midi_out = mido.open_output(midi_out)
        self.midi_in = mido.open_input(midi_in)
        self.setup_in_progress = True
        self.midi_in.callback = self.on_midi_in
        self.event_dispatch = None
        self.ready_dispatch = None
        self.raw_dispatch = False
        self.loop = asyncio.new_event_loop()
        self.name = "Base Controller"  # Name of the device
        # MIDI Device Enquiry (SysEx)
        self.midi_out.send(
            mido.Message.from_bytes([0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7])
        )

    def on_event(self, func) -> None:
        """Used to dispatch MIDI events from the controller"""
        if self.event_dispatch is not None:
            raise AkaiProPyError("Event dispatch function is already defined!")
        self.event_dispatch = func

    def on_ready(self, func) -> None:
        if self.ready_dispatch is not None:
            raise AkaiProPyError("Ready event function already defined!")
        self.ready_dispatch = func

    def on_midi_in(self, event) -> None:
        if self.setup_in_progress:
            product_detect_success = self.product_detect(event)
            if product_detect_success and self.ready_dispatch is not None:
                self.ready_dispatch()
        else:
            self.pre_event_dispatch(event)

    def product_detect(self, event) -> bool:
        try:
            if event.data[4] != 6:
                raise ControllerIdentificationError(
                    self, self.midi_in, "Controller did not identify!"
                )
        except KeyError:
            raise ControllerIdentificationError(
                self, self.midi_in, "Controller failed to identify!"
            )
        self.setup_in_progress = False
        return True

    def pre_event_dispatch(self, event) -> None:
        # Ignore if a dispatch event is not set with the on_event decorator
        if self.event_dispatch is None:
            return None

    def start(self):
        """Start the event loop for receiving MIDI messages"""
        self.loop.run_forever()
