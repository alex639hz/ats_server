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
        self.repository = repository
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
        """Runtime step: poll the thermal instrument until the setpoint is reached.

        Runs as a repeating procedure step. Each call takes one temperature
        reading, records it, and either schedules the step to run again after
        1 second or ends the procedure once the timeout has passed.

        State kept in the procedure context between calls:
            thermal_array (list): every temperature reading taken so far.
            start_at (datetime): time of the first call, set when
                ``thermal_array`` is empty.

        Args:
            step_interface: The step's interface; unpacked with
                ``Utils.extract_step_interface`` into the running procedure
                and the step arguments. Expected arguments:
                    timeout_seconds (float): how long to wait, counted from
                    the first call, before giving up.

        Returns:
            str: A status message for the step log. ``"failed set thermal"``
            when the timeout has passed (the procedure moves to exit),
            otherwise ``"seconds for thermal... <elapsed>"`` (the step repeats
            after 1 second).

        Note:
            The setpoint is a placeholder (``12.34``) and is not yet compared
            with the reading, so the step never finishes successfully: it
            repeats until the timeout and then exits.
        """
        procedure, args = Utils.extract_step_interface(step_interface)
        timeou_seconds = args["timeout_seconds"]

        # TODO fetch setpoint from thermal device
        setpoint = 12.34

        measure = self.thermal_get()

        thermal_array: list = procedure.context.attribute_get("thermal_array", [])

        now = framework.get_time_datetime()
        first_run = not len(thermal_array)
        if first_run:
            procedure.context.attribute_set("start_at", now)

        start_at: datetime = procedure.context.attribute_get("start_at", None)
        delta_t = now - start_at

        thermal_array.append(measure)

        procedure.context.attribute_set("thermal_array", thermal_array)

        SIMULATED = True
        if SIMULATED:
            delta_t = len(thermal_array)
        else:
            delta_t = delta_t.total_seconds()

        if delta_t > timeou_seconds:
            procedure.nextstate_exit()
            return "failed set thermal"

        procedure.nextstate_sleep_and_repeat(1)

        return f"seconds for thermal... {delta_t:.1f}"


station = Station()
