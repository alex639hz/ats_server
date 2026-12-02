import logging
import socket

from instrument.instrument_base import InstrumentBase

logger = logging.getLogger("[instrument]")

DEF_TCP_TIMEOUT_SECONDS = 10
DEF_TCP_BYTES_TO_READ = 1024
DEF_TCP_TERMINATION = b"\n"
DEF_TCP_VIRTUAL_HOST = "127.0.0.1"


class InstrumentTcp(InstrumentBase):
    """
    Non-SCPI instrument with a raw TCP connection. Address format: "host:port".

    The socket is opened on first use, so a missing device does not prevent the
    station from starting.
    """

    DEF_ADDRESS: str | None = None

    def __init__(self, conf: dict):
        self._socket: socket.socket | None = None
        super().__init__(conf)

    def connect(self) -> None:
        """Resolve the address only, see open()."""
        if self._virtual:
            self._address = f"{DEF_TCP_VIRTUAL_HOST}:{self._virtual_port}"
        elif not self._address:
            self._address = self.DEF_ADDRESS

    def open(self) -> None:
        if self._socket is not None:
            return
        if not self._address:
            raise ValueError(f"no address defined for instrument: {self._label}")
        host, _, port = self._address.rpartition(":")
        self._socket = socket.create_connection(
            (host, int(port)), timeout=DEF_TCP_TIMEOUT_SECONDS
        )

    def close(self) -> None:
        if self._socket is not None:
            self._socket.close()
            self._socket = None

    def send(self, cmd: str) -> None:
        with self._lock:
            self._send(cmd)

    def send_and_read(self, cmd: str) -> str:
        with self._lock:
            self._send(cmd)
            return self._read_line()

    def _send(self, cmd: str) -> None:
        self.open()
        assert self._socket is not None
        try:
            self._socket.sendall(cmd.encode() + DEF_TCP_TERMINATION)
        except OSError:
            self.close()
            raise

    def _read_line(self) -> str:
        assert self._socket is not None
        data = b""
        try:
            while not data.endswith(DEF_TCP_TERMINATION):
                chunk = self._socket.recv(DEF_TCP_BYTES_TO_READ)
                if not chunk:
                    raise ConnectionError(f"connection closed by: {self._label}")
                data += chunk
        except OSError:
            # drop the socket: a late reply must not be read by the next command
            self.close()
            raise
        return data.decode().strip()
