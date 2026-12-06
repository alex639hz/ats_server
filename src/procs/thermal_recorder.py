"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import json
import logging
import time

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface
from ats_engine.utils import Utils
from project.base_project import BaseProject
from dut.dut_a.dut_a import DutA

# from project.presets.power_integrity import TestBuilderPowerSupply

# from project.template import *

logger = logging.getLogger("[user]")


def runtime_start_thermal_read(self, step_interface: StepInterface):

    def thermal_read(step_interface: StepInterface):
        READ_INTERVAL_SECONDS = 2
        procedure, args = Utils.extract_step_interface(step_interface)
        step_label = procedure.get_active_step().label
        procedure.nextstate_sleep_and_repeat(READ_INTERVAL_SECONDS)
        return f"proc:{procedure.label} step: {step_label}"

    procedure, args = Utils.extract_step_interface(step_interface)
    builder = ProcedureBuilder("thermal_recorder")
    builder.step_call(thermal_read)
    thermal_read_procedure = builder.generate_procedure()
    thermal_read_procedure.start()
    framework.procedure_append(thermal_read_procedure)
    framework.context.attribute_set("thermal_read", thermal_read_procedure)
    return f"proc:{procedure.label} runtime_demo_start_recorder"


def runtime_demo_close_recorder(self, step_interface: StepInterface):
    # return
    # procedure, args = Utils.extract_step_interface(step_interface)
    # step_label = procedure.get_active_step().label
    # framework.log_msg(f"runtime_demo_close_recorder: {""}")
    thermal_read_procedure: Procedure = framework.context.attribute_get("thermal_read")
    thermal_read_procedure.stop()
    pass
