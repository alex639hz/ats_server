"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import logging

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface
from ats_engine.utils import Utils
from instrument.types.thermal import Thermal
from project.project import Project
from instrument.types.serial_instrument import InstrumentSerial
from station import station
from dut.dut_types import *

# from dut.dut_a import
logger = logging.getLogger("[user]")


class UserScritpt:

    user_space_example = "hello world"

    def __init__(self):
        build = ProcedureBuilder("dut_test")
        build.step_call(self.runtime_thermal_set)
        build.step_call(self.runtime_thermal_wait)
        test_proc = build.generate_procedure().start()
        self.test_proc = test_proc
        framework.procedure_append(test_proc)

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
        list = station.list_power_sources()
        thermal = station.get_thermal_instrument()
        print(thermal._label)
        print(list)
        station.power_on()
        station.power_off()
        station.thermal_setpoint(45.5)
        station.thermal_start()
        return f"thermal is set"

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
            procedure.nextstate_exit()

        return msg

    def runtime_read_scope(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        scope: Scope = station.repository.get_instrument_by_label("scope")
        scope.setup()
        scope.get_waveform_auto()
