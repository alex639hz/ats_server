from enum import Enum
import time

from dut.dut_types import *
from dut_a_regmap import DutRegisterMap


class DutActiveationA(Enum):
    ACTIVATE_IDLE = "ACTIVATE_IDLE"
    ACTIVATE_USBTX_10GHZ = "ACTIVATE_USBTX_10GHZ"


class DutA:

    register_map = DutRegisterMap()
    activation_map = DutActiveationA

    def __init__(self):
        self.reg_store: dict[Any, int] = {}

    def open(self):
        self.connection = True

    def close(self):
        self.connection = False

    def write(self, address: RegisterAddress, value: int):
        self.reg_store[address] = value
        time.sleep(0.1)

    def read(self, address: RegisterAddress) -> int:
        return self.reg_store.get(address, 0)

    def activate_idle(self):
        self.connection
        pass

    def activate_usb_tx_10ghz(self):
        self.connection
        pass

    def activate(self, mode):
        if mode == DutActiveationA.ACTIVATE_IDLE:
            self.activate_idle()
        elif mode == DutActiveationA.ACTIVATE_USBTX_10GHZ:
            self.activate_usb_tx_10ghz()
