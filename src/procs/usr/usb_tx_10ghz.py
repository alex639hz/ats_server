"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import logging

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface

# from ats_engine.utils import Utils
from project.station import station
from dut.dut_types import *

# from dut.dut_a import
logger = logging.getLogger("[user]")

USE_CORNER = False


class ExampleUsbTx10Ghz:

    user_space_example = "hello world"

    def __init__(self):

        if USE_CORNER:
            dut_test = self.export_for_corner()
        else:
            dut_test = self.export()

        framework.procedure_append(dut_test)

    def export(self):
        build = ProcedureBuilder("dut_test")

        build.step_call(self.runtime_dut_activate)
        build.step_call(self.runtime_read_scope)
        build.step_call(self.runtime_dut_test)

        dut_test_proc = build.export(append=False)
        return dut_test_proc

    def runtime_dut_activate(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        station.dut.activate(station.dut.activation_map.ACTIVATE_USBTX_10GHZ)

    def runtime_dut_test(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        counter = procedure.context.attribute_get("counter", 0)
        counter = counter + 1
        procedure.context.attribute_set("counter", counter)
        session = procedure.context.attribute_get("session", {})
        msg = f"counter: {counter}"
        sleep_seconds = 3
        max_count = 5

        result = {"param_a": 102.5}

        operations = ["forever", "count"]
        operation = operations[0]
        should_repeat = (
            operation == "forever" or operation == "count" and counter < max_count
        )

        if should_repeat:
            procedure.nextstate_sleep_and_repeat(sleep_seconds)
        else:
            msg = f"completed: {counter}"
            procedure.nextstate_exit()

        return msg

    def runtime_read_scope(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        scope: Scope = station.repository.get_instrument_by_label("scope")
        scope.setup()
        scope.get_waveform_auto()
