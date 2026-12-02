from typing import TYPE_CHECKING, Any, Tuple, NewType, TypeAlias, TypedDict

from instrument.types.scope import Scope
from instrument.types.dmm import Dmm
from instrument.types.power import PowerSupply

_DEF_REG_ADDRESS = 0
_DEF_BIT_INDEX = 1

RegisterAddress = int
BitIndex = int
BitAddress = NewType("BitAddress", Tuple[RegisterAddress, BitIndex])
BitValue = bool

AnyInstrument: TypeAlias = Scope | Dmm | PowerSupply


def extract_bit_address(bit_address: BitAddress) -> Tuple[RegisterAddress, BitIndex]:
    return bit_address[_DEF_REG_ADDRESS], bit_address[_DEF_BIT_INDEX]
