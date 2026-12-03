"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import json
import logging
import time

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface
from ats_engine.utils import Utils
from instrument.instrument_types import InstrumentType
from instrument.types.thermal import Thermal
from project.base_project import BaseProject
from dut.dut_a.dut_a import DutA
from instrument.instrument_repo import repository
from instrument.types.power import PowerSupply
from project.conf import DEF_PATH_CONF_INSTRUMENTS, DEF_PATH_CONF_STATION

logger = logging.getLogger("[station]")


class Station:
    def __init__(self, config: dict | None = None, config_path: str | None = None):

        self.config: dict = {}

        repository.initialize_with_json(DEF_PATH_CONF_INSTRUMENTS)
        self.repository = repository
        self.thermal = self.get_thermal_instrument()

        if config_path is None:
            config_path = str(DEF_PATH_CONF_STATION)

        if config_path is not None:
            with open(config_path, "r", encoding="utf-8") as f:
                file_config = json.load(f)
            if not isinstance(file_config, dict):
                raise ValueError(
                    f"Station config at '{config_path}' must be a JSON object"
                )
            self.config.update(file_config)

        if config is not None:
            if not isinstance(config, dict):
                raise TypeError(f"config must be a dict, got {type(config).__name__}")
            self.config.update(config)

            # logger.info(f"Station config loaded from '{config_path}'")

        pass

    def power_on(self):
        stack = repository.stack_by_type(InstrumentType.POWER)
        [ps.power_on() for ps in stack if isinstance(ps, PowerSupply)]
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

    def runtimt_wait_for_setpoint(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        sample = self.thermal_get()

        procedure.context.attribute_set("thermal", {})
        pass


station = Station()
