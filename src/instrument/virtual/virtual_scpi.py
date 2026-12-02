from instrument.virtual.virtual_base import VirtualInstrumentBase


class VirtualInstrumentScpi(VirtualInstrumentBase):
    """
    Simulated SCPI device. Answers the common commands and passes the rest to
    handle_scpi(), which subclasses implement.
    """

    idn = "V-SCPI-1.0"

    def handle_command(self, cmd: str) -> bytes | None:
        cmd = cmd.strip()
        cmd_u = cmd.upper()

        if cmd_u == "*IDN?":
            return f"{self.idn}\n".encode()

        if cmd_u == "*TST?":
            return b"Test OK\n"

        return self.handle_scpi(cmd)

    def handle_scpi(self, cmd: str) -> bytes | None:
        raise NotImplementedError(f"{type(self).__name__} must implement handle_scpi()")
