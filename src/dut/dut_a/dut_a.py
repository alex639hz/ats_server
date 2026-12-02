import time

from dut.dut_types import *


class DutRegisterMap:
    """Defines the register map of the DUT, with register addresses and bit positions."""

    BIT_ON: BitValue = True
    BIT_OFF: BitValue = False

    REG1 = RegisterAddress(0x0001)
    REG1_SETUP_A = 1
    REG1_SETUP_B = 3
    REG1_SETUP_C = 5
    REG2 = RegisterAddress(0x0002)
    REG2_SETUP_A = 4

    BIT0: BitAddress = BitAddress((REG2, 0))
    BIT1: BitAddress = BitAddress((REG2, 1))


class DutA(DutRegisterMap):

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
