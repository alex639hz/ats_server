import time

from dut.dut_types import *

from enum import Enum


class DutRegisterMap:
    """Defines the register map of the DUT, with register addresses and bit positions."""

    BIT_ON: BitValue = True
    BIT_OFF: BitValue = False

    REG1 = RegisterAddress(0x0001)
    REG1_SETUP_A = 0x0005
    REG1_SETUP_B = 0x0007
    REG1_SETUP_C = 0x000A

    REG2 = RegisterAddress(0x0002)
    REG2_SETUP_A = 0x1004

    BIT0: BitAddress = BitAddress((REG2, 0))
    BIT1: BitAddress = BitAddress((REG2, 1))
