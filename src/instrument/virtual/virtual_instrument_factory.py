from instrument.instrument_base import InstrumentBase
from instrument.instrument_types import InstrumentType
from instrument.virtual.virtual_base import VirtualInstrumentBase
from instrument.virtual.virtual_dmm import VirtualDmm
from instrument.virtual.virtual_scope import VirtualScope
from instrument.virtual.virtual_power_supply import VirtualPowerSupply
from instrument.virtual.virtual_thermal import VirtualThermal


def virtual_instrument_factory(instrument: InstrumentBase) -> VirtualInstrumentBase:

    instrument_type = instrument.get_type()
    if instrument_type is InstrumentType.SCOPE:
        return VirtualScope(instrument)
    elif instrument_type is InstrumentType.POWER:
        return VirtualPowerSupply(instrument)
    elif instrument_type is InstrumentType.DMM:
        return VirtualDmm(instrument)
    elif instrument_type is InstrumentType.THERMAL:
        return VirtualThermal(instrument)
    else:
        raise Exception(
            f"Virtual Instrument Factory got unknown instrument_type: {instrument_type}"
        )
