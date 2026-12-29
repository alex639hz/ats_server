"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import logging
import time

from instrument.instrument_types import InstrumentType
from instrument.types.thermal import Thermal
from dut.dut_a.dut_a import DutA
from instrument.instrument_repo import repository
from instrument.types.power import PowerSupply
from project.conf import PATH_INSTRUMENTS
from datetime import datetime, timezone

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
        if not isinstance(project, dict):
            raise ValueError("'project' in station config must be a JSON object")
        self.project = dict(project)

        self.dut = DutA()

        repository.initialize_with_json(PATH_INSTRUMENTS)
        self.repository = repository
        self.thermal = self.get_thermal_instrument()

    def power_on(self):
        project_name = self.project["name"]
        stack = repository.stack_by_type(InstrumentType.POWER)
        list = [ps.power_on() for ps in stack if isinstance(ps, PowerSupply)]
        return self

    def power_off(self):
        stack = repository.stack_by_type(InstrumentType.POWER)
        [ps.power_off() for ps in stack if isinstance(ps, PowerSupply)]
        return self

    def list_power_sources(self):
        stack = repository.stack_by_type(InstrumentType.POWER)
        results = stack.get_labels()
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
