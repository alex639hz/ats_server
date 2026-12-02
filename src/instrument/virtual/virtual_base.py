from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from instrument.instrument_base import InstrumentBase


class VirtualInstrumentBase:
    """
    Parent of every virtual instrument: the simulated device behind a real
    instrument object, whose parameters it mirrors.

    Not an InstrumentBase: it must not be registered in the repository, where it
    would replace the instrument it simulates.
    """

    def __init__(self, instrument: InstrumentBase) -> None:
        self._instrument = instrument
        self._label = instrument.get_label()
        self._model = instrument.get_model()
        self._type = instrument.get_type()
        self._channel = instrument.get_channel()
        self._virtual_port = instrument.get_virtual_port()

    def get_label(self) -> str:
        return self._label

    def get_model(self):
        return self._model

    def get_type(self):
        return self._type

    def get_virtual_port(self):
        return self._virtual_port

    def handle_command(self, cmd: str) -> bytes | None:
        raise NotImplementedError(
            f"{type(self).__name__} must implement handle_command()"
        )
