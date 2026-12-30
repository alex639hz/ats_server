"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import importlib
import logging
import time

from ats_engine.procedure import Procedure
from instrument.instrument_types import InstrumentType
from instrument.types.thermal import Thermal
from dut.dut_a.dut_a import DutA
from instrument.instrument_repo import repository
from instrument.types.power import PowerSupply
from project.conf import PATH_INSTRUMENTS
from datetime import datetime, timezone
from procs.boot.validator_proc import export_procedure as export_validator

logger = logging.getLogger("[station]")


_station: Station | None = None


def set_station(station: Station) -> None:
    """Register the loaded station (called by the boot procedure)."""
    global _station
    _station = station


def get_station() -> Station:
    """The loaded station. Raises RuntimeError if boot has not loaded it yet."""
    if _station is None:
        raise RuntimeError("station not loaded yet (boot procedure has not run)")
    return _station


class Station:
    def __init__(self, config: dict):
        """Build the station from config (db document or station.json)."""
        if not isinstance(config, dict):
            raise TypeError(f"config must be a dict, got {type(config).__name__}")
        self.config = dict(config)

        project = self.config.get("project", {})

        self.project = dict(project)

        self.dut = DutA()

        repository.initialize_with_json(PATH_INSTRUMENTS)
        self.inst = repository
        self.thermal = self.get_thermal_instrument()

    def power_on(self):
        power_sequence_on = self.project.get("power_sequence_on")
        project_name = self.project["name"]
        stack = repository.stack_by_type(InstrumentType.POWER)
        list = [ps.power_on() for ps in stack if isinstance(ps, PowerSupply)]
        return self

    def power_off(self):
        stack = repository.stack_by_type(InstrumentType.POWER)
        [ps.power_off() for ps in stack if isinstance(ps, PowerSupply)]
        return self

    def list_power_sources(self):
        repository.stack_by_type(InstrumentType.POWER)
        results = repository.stack_get_labels()
        return results

    def get_thermal_instrument(self) -> Thermal:
        """Return the first registered thermal instrument."""
        # iterate the repository directly: its shared stack is overwritten by
        # every stack_by_type() call
        for instrument in repository:
            if isinstance(instrument, Thermal):
                return instrument
        raise RuntimeError(f"no thermal instrument defined in '{PATH_INSTRUMENTS}'")

    def thermal_start(self):
        self.thermal.start()

    def thermal_stop(self):
        self.thermal.stop()

    def thermal_setpoint(self, setpoint):
        self.thermal.set_setpoint(setpoint)

    def thermal_get(self):
        return self.thermal.get_temperature()

    def load_test_script_from_fs(self, test_name="usb3_tx_example_proc.py"):
        """return built proc from /procs/testers/<test_name>.py"""

        module_name = f"procs.testers.{test_name}"
        try:

            imp = importlib.import_module(module_name)
            proc: Procedure = imp.export_procedure()
            export_validator([proc])
            return proc
        except Exception as err:
            logger.error(f"test '{test_name}' failed to load: {err}")
