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

USE_CORNER = False


class UserScritpt:

    user_space_example = "hello world"

    def __init__(self):

        self.base_project = BaseProject({})
        if USE_CORNER:
            dut_test = self.export_for_corner()
        else:
            dut_test = self.export_for_standalone()

        framework.procedure_append(dut_test)

    def export_for_standalone(self):
        build = ProcedureBuilder("dut_test")

        build.step_call(self.runtime_dut_activate)
        build.step_call(self.runtime_read_scope)
        build.step_call(self.runtime_dut_test)

        dut_test_proc = build.export(append=False)
        return dut_test_proc

    def export_for_corner(self):
        build = ProcedureBuilder("dut_test")

        SHOULD_CREATE_SESSION = True
        if SHOULD_CREATE_SESSION:
            build.step_call(BaseProject.runtime_create_session)

        SHOULD_CREATE_TEST = True
        if SHOULD_CREATE_TEST:
            build.step_call(BaseProject.runtime_create_test)

        THERMAL_USE_EN = True
        if THERMAL_USE_EN:
            build.step_call(self.runtime_thermal_set)
            build.step_call(station.runtimt_wait_for_setpoint, {"timeout_seconds": 5})

        build.step_call(self.runtime_read_scope)
        build.step_call(self.runtime_dut_test)

        THERMAL_USE_EN = True
        if THERMAL_USE_EN:
            build.step_call(self.runtime_thermal_set, {"setpoint": 45.6})
            build.step_call(station.runtimt_wait_for_setpoint, {"timeout_seconds": 5})

        dut_test_proc = build.export(append=False)
        return dut_test_proc

    def runtime_visa(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)

        instrument = InstrumentSerial(6)
        msg_from_visa = instrument.send_and_read(
            address=1, command=13, params={"param1": 22}
        )
        instrument.close()

        return msg_from_visa

    def runtime_dut_activate(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        station.dut.activate(station.dut.activation_map.ACTIVATE_USBTX_10GHZ)

    def runtime_dut_test(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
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

    def runtime_thermal_set(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        setpoint = args["setpoint"]
        power_supplies_list = station.list_power_sources()
        thermal_device = station.get_thermal_instrument()
        station.power_on()
        station.power_off()
        station.thermal_setpoint(setpoint)
        station.thermal_start()
        return f"thermal list:{power_supplies_list}, thermal_device:{thermal_device.get_label()}"

    def runtime_read_scope(self, step_interface: StepInterface):
        procedure, args = Utils.extract_step_interface(step_interface)
        scope: Scope = station.repository.get_instrument_by_label("scope")
        scope.setup()
        scope.get_waveform_auto()
