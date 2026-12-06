"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import logging

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface
from ats_engine.utils import Utils
from instrument.types.thermal import Thermal
from instrument.types.serial_instrument import InstrumentSerial
from project.base_project import BaseProject
from project.station import station
from dut.dut_types import *

# from dut.dut_a import
logger = logging.getLogger("[user]")


class UserScritpt:

    user_space_example = "hello world"

    def __init__(self):
        dut_test = self.export()
        SHOULD_USE_BASE_PROJECT = True
        if SHOULD_USE_BASE_PROJECT:
            base_project = BaseProject({})
            dut_test = base_project.export(dut_test)

        framework.procedure_append(dut_test)

    def export(self):
        build = ProcedureBuilder("dut_test")
        build.step_call(self.runtime_thermal_set)
        build.step_call(self.runtime_thermal_wait)
        build.step_call(self.runtime_read_scope)
        build.step_call(self.runtime_dut_test)
        dut_test_proc = build.export(append_to_engine=False)
        return dut_test_proc

    def runtime_visa(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)

        instrument = InstrumentSerial(6)
        msg_from_visa = instrument.send_and_read(
            address=1, command=13, params={"param1": 22}
        )
        instrument.close()

        return msg_from_visa

    def runtime_dut_test(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        counter = procedure.context.attribute_get("counter", 0)
        counter = counter + 1
        procedure.context.attribute_set("counter", counter)
        msg = f"counter: {counter}"
        sleep_seconds = 3
        max_count = 5

        operation = ["forever", "count"][0]

        if operation == "forever":
            procedure.nextstate_sleep_and_repeat(sleep_seconds)
        elif operation == "count":
            if counter < max_count:
                procedure.nextstate_sleep_and_repeat(sleep_seconds)
            else:
                msg = f"completed: {counter}"
                procedure.nextstate_exit()

        return msg

    def runtime_thermal_set(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        power_supplies_list = station.list_power_sources()
        thermal_device = station.get_thermal_instrument()
        station.power_on()
        station.power_off()
        station.thermal_setpoint(45.5)
        station.thermal_start()
        return f"thermal is set LIST:{power_supplies_list}, thermal_device:{thermal_device.get_label()}"

    def runtime_thermal_wait(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)

        temprature = station.thermal_get()

        counter = procedure.context.attribute_get("counter", 0)
        counter = counter + 1
        procedure.context.attribute_set("counter", counter)
        msg = f"counter: {counter}"
        sleep_seconds = 1
        max_count = 5

        if counter < max_count:
            procedure.nextstate_sleep_and_repeat(sleep_seconds)
        else:
            msg = f"completed: {counter}"
            # procedure.nextstate_exit()

        return msg

    def runtime_read_scope(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        scope: Scope = station.repository.get_instrument_by_label("scope")
        scope.setup()
        scope.get_waveform_auto()
