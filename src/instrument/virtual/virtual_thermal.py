from instrument.virtual.virtual_tcp import VirtualInstrumentTcp


class VirtualThermal(VirtualInstrumentTcp):

    def handle_command(self, cmd: str) -> bytes | None:
        # TODO implement the thermal device protocol
        return b"ERROR\n"
