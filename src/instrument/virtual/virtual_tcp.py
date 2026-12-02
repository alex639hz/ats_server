from instrument.virtual.virtual_base import VirtualInstrumentBase


class VirtualInstrumentTcp(VirtualInstrumentBase):
    """Simulated non-SCPI device. Subclasses implement handle_command()."""
