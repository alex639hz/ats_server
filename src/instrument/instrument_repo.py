import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any
from instrument.instrument_types import InstrumentType

# from instruments.instrument_repo import repository

# from engine.instruments.types.instrument_thermal_head import InstrumentThermalHead

# AnyInstrument = InstrumentDmm | InstrumentPowerSupply | InstrumentScope

if TYPE_CHECKING:
    from instrument.instrument_base import InstrumentBase

# if TYPE_CHECKING:
#     from engine.instruments.instrument_factory import AnyInstrument

logger = logging.getLogger(__name__)


class RepoStack:

    stack: list[InstrumentBase] = []

    def __init__(self) -> None:
        pass

    def append(self, element: InstrumentBase):
        self.stack.append(element)

    def clear(self):
        self.stack.clear()

    def get_labels(self) -> list[str]:
        return [instrument.get_label() for instrument in self.stack]

    def get_element_by_index(self, index):
        return self.stack[index]

    def __iter__(self):
        return iter(self.stack)

    def __len__(self):
        return len(self.stack)


class InstrumentRepo:

    repo: dict[str, InstrumentBase] = {}
    stack = RepoStack()

    def __init__(self):
        pass

    def __iter__(self):
        return iter(self.repo.values())

    def __len__(self):
        return len(self.repo.values())

    def add(self, instrument: InstrumentBase):
        """Called by InstrumentBase for every initialized instrument."""
        self.repo[instrument.get_label()] = instrument

    def get_instrument_by_label(self, label) -> Any:
        inst = self.repo.get(label)
        return inst

    def get_instrument_by_label_or_throw(self, label) -> Any:
        inst = self.get_instrument_by_label(label)

        if inst is None:
            raise Exception(f"instrument not found: {label}")

        return inst

    def get_all_labels(self):
        # res = []
        # for label in self.repo.keys():
        #     res.append(label)
        # return res
        self.stack_all()
        result = self.stack.get_labels()

    def stack_by_type(self, instrument_type: InstrumentType):
        """Collect all registered instruments of the given type (e.g. InstrumentType.POWER),
        in registration order, store them in self.stack and return it."""

        # rebuild from scratch so repeated calls don't accumulate duplicates
        self.stack.clear()
        for inst in self.repo.values():
            if inst.get_type() is instrument_type:
                self.stack.append(inst)
        return self.stack

    def stack_all(self):
        self.stack.clear()
        for inst in self.repo.values():
            self.stack.append(inst)
        return self.stack

    # def get_labels_by_type(self, instrument_type: InstrumentType) -> list[str]:
    #     self.stack_by_type(instrument_type).get_labels()
    #     return self.stack.get_labels()

    def request_all_instruments_model(self):
        res = []
        # for instrument_label, instrument_instance in self.repo.items():
        #     res.append(instrument_instance.api_std_idn())
        # return res

    def initialize_with_json(self, json_path):
        path: Path = Path(json_path)
        with path.open(encoding="utf-8") as f:
            json_payload = json.load(f)

        for instrument in json_payload:
            self.instrument_factory(instrument)

    @staticmethod
    def is_instance_of_or_throw(instrument: InstrumentBase, instance: Any) -> bool:
        if not isinstance(instrument, instance):
            raise Exception(
                f"incorrect instrument type: {instrument.get_label()} is not an instance of {instance.__name__}"
            )
        return True

    def instrument_factory(self, instrument={}):
        from instrument.types.power import PowerSupply
        from instrument.types.scope import Scope
        from instrument.instrument_types import InstrumentType
        from instrument.types.thermal import Thermal

        existing_instrument = repository.get_instrument_by_label(instrument["label"])
        if existing_instrument:
            return existing_instrument

        instrument_type = instrument["type"]
        if instrument_type == InstrumentType.DMM.value:
            from instrument.types.dmm import Dmm

            new_instrument = Dmm(instrument)
        elif instrument_type == InstrumentType.POWER.value:
            new_instrument = PowerSupply(instrument)
        elif instrument_type == InstrumentType.SCOPE.value:
            new_instrument = Scope(instrument)
        elif instrument_type == InstrumentType.THERMAL.value:
            new_instrument = Thermal(instrument)
        else:
            raise Exception(f"Unknown instrument type: {instrument_type}")

        # InstrumentBase registers the new instrument in the repository
        return new_instrument


repository = InstrumentRepo()
