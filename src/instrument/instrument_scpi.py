import pyvisa
import threading
import queue
import logging
import numpy as np
from typing import Final, List, cast
from io import BufferedWriter
from pyvisa.resources import MessageBasedResource
from enum import Enum
from ats_engine.utils import Utils
from instrument.instrument_base import InstrumentBase
from instrument.instrument_types import InstrumentType

logger = logging.getLogger("[instrument]")

DEF_VISA_VIRTUAL = False
DEF_VISA_BACKEND = "pyvisa-py"
DEF_VERIFY_CONNECTION_AT_INIT = True
DEF_VISA_TIMEOUT_SECONDS = 60
DEF_STREAM_CHUNK_SIZE = 128
DEF_TERMINATION_NEWLINE = "\n"
DEF_TERMINATION_NONE = None
# DEF_READ_TERMINATION_QUERY = "\n"
# DEF_READ_TERMINATION_BIGQUERY = None
# DEF_WRITE_TERMINATION_CHAR = "\n"
DEF_SHOULD_LOG_SCPI = False
# TODO visa_resource_manager should be closed on app exit i.e. engine.close()
visa_resource_manager = pyvisa.ResourceManager()


class InstrumentScpi(InstrumentBase):
    """Instrument controlled with SCPI commands over VISA."""

    connection: MessageBasedResource = None  # type: ignore[assignment]

    class ScpiOperation(Enum):
        WRITE = "WRITE"
        QUERY = "QUERY"
        BIG_QUERY = "BIG_QUERY"

    def __init__(self, conf: dict):
        # base calls self.connect() and registers the instrument in the repository
        super().__init__(conf)

        if self._use_thread:
            self._q_req: queue.Queue = queue.Queue()
            self._stop_event = threading.Event()
            self._thread = Utils.thread_define(
                f"{self._label}Thread", self.thread_method
            )
            self._thread.start()

    def connect(self) -> None:
        if not self._address:
            return

        try:
            connection = visa_resource_manager.open_resource(self._address)
        except Exception as err:
            error_msg = (
                f"Failed open VISA. Instrument={self._label}, address={self._address}"
            )
            logger.error(error_msg)
            raise Exception(error_msg) from err

        self.connection = cast(MessageBasedResource, connection)
        self.connection.read_termination = DEF_TERMINATION_NEWLINE
        self.connection.write_termination = DEF_TERMINATION_NEWLINE
        self.connection.chunk_size = DEF_STREAM_CHUNK_SIZE
        self.connection.timeout = (
            self._conf.get("timeout") or DEF_VISA_TIMEOUT_SECONDS * 1000
        )

        if DEF_VERIFY_CONNECTION_AT_INIT:
            self._idn = self.std_idn()
            logger.info(self._idn)

    def request(
        self,
        scpi_cmd,
        callback=None,
        scpi_operation: InstrumentScpi.ScpiOperation | None = None,
    ):

        if scpi_operation == None:
            scpi_operation = InstrumentScpi.get_scpi_operation(scpi_cmd)

        scpi_req = (scpi_operation, scpi_cmd, callback)

        res = self._scpi_request(scpi_req)

        if callable(callback):
            callback(res)

        return res

    """_io_loop: Single-thread per instrument for VISA access. Handles blocking calls."""

    def thread_method(self):
        # TODO TBD what to do with connection errors? should repeat?
        while not self._stop_event.is_set():

            # TODO add timeout to allow signal thread about shutdown
            try:
                # Allow graceful shutdown
                scpi_req = self._q_req.get(timeout=0.5)
            except queue.Empty:
                continue

            if not scpi_req:
                break

            log_msg = self._scpi_request(scpi_req)
            if DEF_SHOULD_LOG_SCPI:
                logger.info(log_msg)

    def _scpi_request(self, scpi_req):
        # with self._lock:
        scpi_operation, scpi_cmd, callback = scpi_req

        res = "OK"
        if scpi_operation == InstrumentScpi.ScpiOperation.WRITE:
            self.connection.read_termination = DEF_TERMINATION_NEWLINE
            self.connection.write(scpi_cmd)  # type: ignore
            log_msg = f"{self._label} -> '{scpi_cmd}']'"
        elif scpi_operation == InstrumentScpi.ScpiOperation.QUERY:
            self.connection.read_termination = DEF_TERMINATION_NEWLINE
            try:
                res = self.connection.query(scpi_cmd)
            except Exception as err:
                pass
            log_msg = f"{self._label} -> '{scpi_cmd}' -> '{res}]'"
        elif scpi_operation == InstrumentScpi.ScpiOperation.BIG_QUERY:

            bin_filepath = self._scpi_query_v1(scpi_req)
            log_msg = f"{self._label}\t{scpi_cmd}\t{str(bin_filepath)}"
        else:
            raise Exception("Unknown SCPI operation")

        if callable(callback):
            callback(res)

        return res

    def _scpi_query_v1(self, scpi_req):
        # with self._lock:
        scpi_operation, scpi_cmd, callback = scpi_req

        # self.connection.read_termination = DEF_TERMINATION_NONE

        # TODO session context should be provided in the queue
        # session = global_context.get_session()
        # active_procedure = session.get(DEF_GLOBAL_SESSION_FIELDS.ACTIVE_PROCEDURE)

        # procedure_label = Utils.procedure_get_label(active_procedure)
        ##################################################################

        # base_path1: str = global_context.get_field_by_section_and_key(
        #     DEF_GLOBAL_SECTIONS.PATHS,
        #     DEF_GLOBAL_PATHS.RECORDS_BASE_PATH,
        # )

        # session_label: str = (
        #     global_context.get_field_by_section_and_key(
        #         DEF_GLOBAL_SECTIONS.SESSION,
        #         DEF_GLOBAL_SESSION_FIELDS.SESSION_LABEL,
        #     )
        #     or "my-session"
        # )

        ##################################################################

        # now_ts = int(time.time())
        # time_suffix = datetime.fromtimestamp(now_ts).strftime("%y_%m_%d_%H%M%S")

        # base_filepath: Path = (
        #     Path(base_path1)
        # / session_label
        # / procedure_label
        # / time_suffix
        # / self._label
        # / "data"
        # )

        # bin_filepath = base_filepath.with_suffix(".bin")
        # bin_filepath.parent.mkdir(parents=True, exist_ok=True)

        # ##################################################################

        # with open(bin_filepath, "wb") as binary_file:
        #     self.connection.write(scpi_cmd)
        #     self.stream_scpi_to_binary(binary_file)

        # INCLUDE_TEXT = False
        # if INCLUDE_TEXT:
        #     # self.convert_bin_to_txt(bin_filepath, bin_filepath.with_suffix(".txt"))
        #     pass
        # # log_msg = f"{self._label}\t{scpi_cmd}\t{str(bin_filepath)}"
        # return bin_filepath
        pass

    # =================================================
    # convert_bin_to_txt
    # =================================================

    def stream_scpi_to_binary(
        self,  # pyvisa.resources.MessageBasedResource,
        outfile: BufferedWriter,
    ) -> None:
        """
        Read IEEE-488.2 binary block from a PyVISA instrument,
        stream it to a binary file, and print it as signed 8-bit integers.
        """

        # --- Read '#' ---
        hash_char = self.connection.read_bytes(1)
        if hash_char != b"#":
            raise ValueError(f"Expected binary block, got {hash_char!r}")

        # --- Read number of digits ---
        n_digits = int(self.connection.read_bytes(1))
        if n_digits <= 0:
            raise ValueError("Invalid binary block header")

        # --- Read payload length ---
        length_bytes = self.connection.read_bytes(n_digits)
        total_len = int(length_bytes.decode("ascii"))
        data_list: list[np.int8] = []
        # --- Stream payload ---
        remaining = total_len

        while remaining > 0:
            to_read = min(DEF_STREAM_CHUNK_SIZE, remaining)

            chunk = self.connection.read_bytes(to_read)
            outfile.write(chunk)

            # Parse as signed 8-bit integers
            byte = np.frombuffer(chunk, dtype=np.int8)
            data_list.extend(byte)
            # logger.info(byte)

            remaining -= len(chunk)

        outfile.flush()
        # for value in data_list:
        # logger.info(value)

    def std_request_q(self, scpi_cmd, callback=None):
        scpi_operation = InstrumentScpi.get_scpi_operation(scpi_cmd)
        scpi_req = (scpi_operation, scpi_cmd, callback)
        self._q_req.put(scpi_req)
        return None

    def request_str(self, cmd: str) -> str:
        return str(self.request(cmd))

    def request_int(self, cmd: str) -> int:
        return int(self.request(cmd))

    def request_float(self, cmd: str) -> float:
        return float(self.request(cmd))

    def std_idn(self, callback=None):
        return self.request("*IDN?", callback)

    def std_opc_query(self):
        return self.request("*OPC?")

    def std_opc(self):
        return self.request("*OPC")

    def std_wait(self):
        return self.request("*WAI")

    def std_esr(self):
        return self.request("*ESR?")

    def std_stb(self):
        return self.request("*STB?")

    def std_pder(self):
        return self.request(":PDER?")

    def std_rst(self):
        self.request("*RST")

    def std_cls(self):
        self.request("*CLS")

    def std_test(self, callback=None):
        return self.request("*TST?", callback)

    def api_rst_and_opc(self):
        self.std_rst()
        self.std_cls()
        res = self.std_opc_query()
        # logger.info(f"{self._label} reset completed")
        return res

    def close(self) -> None:
        if self.connection is not None:
            self.connection.close()

    # TODO verify if needed: virtual_server_start_many
    @staticmethod
    def virtual_server_start_many(instruments: List[InstrumentScpi]) -> None:
        """
        Iterate over a list of instruments and start a thread for each virtual instrument.

        Args:
            instruments (List[Instrument]): The list of instruments.
        """

        def start_thread(instrument: InstrumentScpi) -> None:
            if instrument._virtual:
                thread = Utils.thread_define(
                    f"Virtual_{instrument._label}",
                    start_virtual_instrument,
                    (instrument,),
                )
                # thread = `threading.Thread`(
                #     target=start_virtual_instrument, args=(instrument,)
                # )
                thread.start()
            # else:
            # Handle non-virtual instruments as needed
            # print(f"Non-virtual instrument: {instrument.instrument_type}")

        def start_virtual_instrument(instrument: InstrumentScpi) -> None:
            # runpy.run_module(f"{instrument.instrument_type}")
            pass

        for instrument in instruments:
            start_thread(instrument)

    @staticmethod
    def aux_init_config(label, model, address):

        try:
            model = InstrumentScpi.Models(model)
            # except ValueError:
            # raise ValueError(f"Invalid step value: {step}")
        except Exception:
            pass

        # if not isinstance(step, (Steps, str)):
        # raise TypeError(f"Expected Steps or str, got {type(step)}")

        model_to_type_map = {
            InstrumentScpi.Models.DMM_MODEL_34401: InstrumentType.DMM,
            InstrumentScpi.Models.DMM_MODEL_K2000: InstrumentType.DMM,
            InstrumentScpi.Models.DMM_MODEL_K2100: InstrumentType.DMM,
            InstrumentScpi.Models.DMM_MODEL_K2100: InstrumentType.DMM,
            InstrumentScpi.Models.DMM_MODEL_OTHER: InstrumentType.DMM,
            InstrumentScpi.Models.POWER_SUPPLY_MODEL_OTHER: InstrumentType.POWER,
        }

        instrument_type = model_to_type_map[model].value

        return {
            "label": label,
            "model": model,
            "type": instrument_type,
            "address": address,
        }

    @staticmethod
    def get_scpi_operation(scpi_cmd) -> InstrumentScpi.ScpiOperation:
        is_query = InstrumentScpi.is_scpi_query(scpi_cmd)
        is_big_query = InstrumentScpi.is_scpi_big_query(scpi_cmd)

        # if is_big_query:
        #     return Instrument.ScpiOperation.BIG_QUERY
        if is_query:
            return InstrumentScpi.ScpiOperation.QUERY
        else:
            return InstrumentScpi.ScpiOperation.WRITE

    @staticmethod
    def is_scpi_query(cmd: str) -> bool:
        """Returns True if the command is a SCPI query (i.e., ends with a '?'). This is a simple heuristic and may not cover all cases, but it works for most standard SCPI commands."""
        header = cmd.strip().split(maxsplit=1)[0]
        return header.endswith("?")

    @staticmethod
    def is_scpi_big_query(scpi_cmd: str) -> bool:
        # Common SCPI keywords that usually return binary block data
        _BIG_QUERY_KEYWORDS: Final[tuple[str, ...]] = (
            "WAV",
            "WAVE",
            "DATA",
            "TRAC",
            "TRACE",
            "MMEM",
            "MEM",
            "HCOP",
            "HCOPY",
            "DIG",
            "DIGITIZE",
            "CAPT",
            "IMAGE",
            "IMAG",
            "SCREEN",
            "SYST:SET",
            "SYSTEM:SET",
        )

        """
        Returns True if the SCPI command is likely to return binary block data.
        """
        if not scpi_cmd:
            return False

        scpi_cmd = scpi_cmd.strip().upper()

        # 1. Must be a query
        if "?" not in scpi_cmd:
            return False

        # 2. Match known binary-producing keywords
        for keyword in _BIG_QUERY_KEYWORDS:
            if keyword in scpi_cmd:
                return True

        return False
