import socket
import threading
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from instrument.virtual.virtual_base import VirtualInstrumentBase


HOST = "127.0.0.1"
DEF_BYTES_TO_READ = 1024
DEF_SHOULD_LOG = False

logger = logging.getLogger("[virtual]")


def logger_cmd(log_msg: str) -> None:
    if DEF_SHOULD_LOG:
        logger.info(log_msg)


def client_handler(
    conn: socket.socket, addr, virtual_instrument: VirtualInstrumentBase
) -> None:
    buffer = b""

    try:
        logger_cmd(f"{virtual_instrument.get_label()}\tCONNECT:\t{addr}")

        while True:
            chunk = conn.recv(DEF_BYTES_TO_READ)
            if not chunk:
                break

            buffer += chunk

            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                cmd = line.decode(errors="ignore").strip()
                logger_cmd(f"{virtual_instrument.get_label()}\tRX:\t{cmd}")

                response = virtual_instrument.handle_command(cmd)
                if response is not None:
                    if isinstance(response, str):
                        response = response.encode()

                    conn.sendall(response)
                    logger_cmd(f"{virtual_instrument.get_label()}\tTX:\t{response!r}")

    except Exception as e:
        logger.exception("%s\tERROR:\t%s", virtual_instrument.get_label(), e)

    finally:
        conn.close()
        logger_cmd(f"{virtual_instrument.get_label()}\tDISCONNECT:\t{addr}")


def start_server(virtual_instrument: VirtualInstrumentBase) -> None:
    """Listen on the virtual port and serve clients in a background thread.

    The port is listening when this returns, so a client may connect immediately.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, virtual_instrument.get_virtual_port()))
        s.listen(5)
    except BaseException:
        s.close()
        raise

    threading.Thread(
        name=f"Virtual_{virtual_instrument.get_label()}",
        target=accept_loop,
        args=(s, virtual_instrument),
        daemon=True,
    ).start()


def accept_loop(s: socket.socket, virtual_instrument: VirtualInstrumentBase) -> None:
    with s:
        while True:
            conn, addr = s.accept()
            threading.Thread(
                name=f"vInstrThread-{addr[0]}:{addr[1]}",
                target=client_handler,
                args=(conn, addr, virtual_instrument),
                daemon=True,
            ).start()
