import logging
import threading
import types
from enum import Enum

from instrument.instrument_repo import repository
from instrument.instrument_types import InstrumentType

logger = logging.getLogger("[instrument]")


class InstrumentBase:
    """
    Parent of every instrument, regardless of its protocol.

    Construction order: read conf -> start virtual server (if virtual) ->
    connect() -> register in the repository. An instrument that fails to connect
    is therefore never registered.

    Subclasses implement connect() and close(). connect() runs inside
    InstrumentBase.__init__, so anything it needs must be set before calling
    super().__init__(conf).
    """

    class Models(Enum):
        DMM_MODEL_K2000 = "K2000"
        DMM_MODEL_K2100 = "K2100"
        DMM_MODEL_34401 = "34401"
        DMM_MODEL_OTHER = "DMM_MODEL_OTHER"
        POWER_SUPPLY_MODEL_OTHER = "POWER_MODEL_OTHER"

    def __init__(self, conf: dict):
        self._conf = conf
        self._label: str = conf["label"]
        self._model = str(conf.get("model"))
        self._type = InstrumentType(conf["type"])
        self._address = conf.get("address")
        self._channel = conf.get("channel") or 0
        self._virtual = conf.get("virtual") or False
        self._virtual_port = conf.get("virtual_port")
        self._use_thread = conf.get("use_thread") or False
        self._idn = ""
        self._instruments_repo = repository
        self._lock = threading.Lock()

        if self._virtual:
            self._virtual_server_start()

        self.connect()
        self._instruments_repo.add(self)

    def connect(self) -> None:
        raise NotImplementedError(f"{type(self).__name__} must implement connect()")

    def close(self) -> None:
        raise NotImplementedError(f"{type(self).__name__} must implement close()")

    def get_label(self) -> str:
        return self._label

    def get_model(self):
        return self._model

    def get_type(self) -> InstrumentType:
        return self._type

    def get_address(self):
        return self._address

    def get_channel(self):
        return self._channel

    def get_virtual_port(self):
        return self._virtual_port

    def is_virtual(self) -> bool:
        return self._virtual

    def _virtual_server_start(self) -> None:
        # imported here so that real instruments don't depend on virtual ones
        from instrument.virtual.virtual_instrument_factory import (
            virtual_instrument_factory,
        )
        from instrument.virtual.virtual_instrument_server import start_server

        start_server(virtual_instrument_factory(self))

    # @staticmethod
    # def aux_std_call_method_on_many(method_ref, instances):
    #     functions = InstrumentBase.aux_std_get_func_refs_on_many(method_ref, instances)
    #     for func in functions:
    #         func()

    # @staticmethod
    # def aux_std_get_func_refs_on_many(method_ref, instances):

    #     if isinstance(method_ref, str):
    #         func_name = method_ref

    #     elif isinstance(method_ref, (types.FunctionType, types.MethodType)):
    #         func_name = method_ref.__name__

    #     else:
    #         raise TypeError(
    #             f"Unsupported type: {type(method_ref).__name__}. "
    #             "Expected str or method/function."
    #         )

    #     refs = []
    #     for instance in instances:
    #         method = getattr(instance, func_name)
    #         refs.append(method)

    #     return refs

    # @staticmethod
    # def get_by_label(label=""):
    #     existing_instrument = repository.get_instrument_by_label(label)
    #     if not existing_instrument:
    #         raise Exception(f"instrument labeled: {label} not in repository")
    #     return existing_instrument

    # @staticmethod
    # def get_by_labels(labels=[]):
    #     instances = []
    #     for label in labels:
    #         instance = InstrumentBase.get_by_label(label)
    #         instances.append(instance)
    #     return instances
