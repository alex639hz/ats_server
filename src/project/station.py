"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import json
import logging
import time

from instrument.instrument_types import InstrumentType
from instrument.types.thermal import Thermal
from dut.dut_a.dut_a import DutA
from instrument.instrument_repo import repository
from instrument.types.power import PowerSupply
from project.conf import (
    DEF_PATH_CONF_INSTRUMENTS,
    DEF_PATH_CONF_PROJECT,
    DEF_PATH_CONF_STATION,
)
from datetime import datetime, timezone

logger = logging.getLogger("[station]")


class Station:
    def __init__(
        self,
        config: dict | None = None,
        config_path: str | None = None,
        project_path: str | None = None,
    ):

        self.config: dict = {}
        self.project: dict = {}
        self.dut = DutA()

        repository.initialize_with_json(DEF_PATH_CONF_INSTRUMENTS)
        self.repository = repository  # for external use ie. station.repository.get_instrument_by_label("scope")
        self.thermal = self.get_thermal_instrument()

        if config_path is None:
            config_path = str(DEF_PATH_CONF_STATION)

        with open(config_path, "r", encoding="utf-8") as f:
            file_config = json.load(f)
        if not isinstance(file_config, dict):
            raise ValueError(f"Station config at '{config_path}' must be a JSON object")
        self.config.update(file_config)

        if project_path is None:
            project_path = str(DEF_PATH_CONF_PROJECT)

        if project_path is not None:
            with open(project_path, "r", encoding="utf-8") as f:
                file_config = json.load(f)
            if not isinstance(file_config, dict):
                raise ValueError(f"failed: {project_path}")
            self.project.update(file_config)

        if config is not None:
            if not isinstance(config, dict):
                raise TypeError(f"config must be a dict, got {type(config).__name__}")
            self.config.update(config)

        pass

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
        raise RuntimeError(
            f"no thermal instrument defined in '{DEF_PATH_CONF_INSTRUMENTS}'"
        )

    def thermal_start(self):
        self.thermal.start()

    def thermal_stop(self):
        self.thermal.stop()

    def thermal_setpoint(self, setpoint):
        self.thermal.set_setpoint(setpoint)

    def thermal_get(self):
        return self.thermal.get_temperature()


station = Station()
