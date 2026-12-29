"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from datetime import datetime
import logging

# from engine import utils
from ats_engine.constants import DEF_OK
from ats_engine.framework import framework
from ats_engine.logger import create_log
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder

# from engine.constants import *

# from instruments.instrument import Instrument
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils

from project.conf import PATH_SESSION
from project.station import get_station
from instrument.instrument_repo import repository
from instrument.types.power import PowerSupply
from instrument.types.dmm import Dmm

from project.validation_session import DEF_PASS, ValidationSession

# from project.instruments.types.instrument_scope import Scope
# from project.presets.power_integrity import TestBuilderPowerSupply
# from project.template import *

# from project.dut.dut_a import DutA

logger = logging.getLogger("[user]")


class BaseProject:
    def __init__(self, config={}):
        self.config = config

    def export(self, procedure: Procedure, append_to_engine=False):
        build = ProcedureBuilder("base_project")
        build.step_call(self.runtime_create_session)
        build.step_call(self.runtime_create_test)
        ENABLE_DUT_TEST = True
        if ENABLE_DUT_TEST:
            build.insert_procedure(procedure)
        build.step_call(self.runtime_update_test_result)
        build.step_call(self.runtime_loop_next)
        base_project_proc = build.export(append=append_to_engine)
        return base_project_proc

    def runtime_demo_init_once(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        step_label = procedure.get_active_step().label
        procedure.nextstate_next()
        return f"runtime_demo_init_once OK"

    def runtime_demo_init_in_loop(self, step_interface: StepInterface):
        # return
        procedure, args = extract_step_interface(step_interface)
        step_label = procedure.get_active_step().label
        # procedure.nextstate_wait_and_repeat(5)
        second_counter = procedure.context.attribute_get("second_counter") or 0
        second_counter += 1
        procedure.context.attribute_set("second_counter", second_counter)

        RUN_FOREVER = False
        if second_counter > 3 and not RUN_FOREVER:
            return

        procedure.nextstate_sleep_and_repeat(1)
        return create_log(f"initialize in loop: {second_counter }", {"hello": "world"})

    def runtime_create_session(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        # print(project_path)
        session_conf = Utils.read_json(PATH_SESSION)
        session = ValidationSession(session_conf)
        procedure.context.attribute_set("session", session)
        return f"session_id: {session.id}"

    def runtime_create_test(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        session: ValidationSession = procedure.context.attribute_get("session")
        session.load_test()
        return f"load_test index: {session.index}"

    def runtime_update_test_result(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        session: ValidationSession = procedure.context.attribute_get("session")
        test_case = session.get_active_case()
        if test_case["result"]:
            session.test_set_pass()
        else:
            session.test_set_fail()
        return DEF_OK

    def runtime_loop_next(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        session: ValidationSession = procedure.context.attribute_get("session")
        session.session_update_result()
        completed = not session.increase_index()

        if completed:
            # procedure.stop()
            return "COMPLETED"

        procedure.nextstate_jump_by_label("runtime_create_test")
        # return f"going next test index: {session.index}"

    def init_repo_by_json(self):
        """Initialize the instrument repository from its JSON configuration."""
        json_path = f"C:/ats_python/src/project/instruments.json"
        repository.initialize_with_json(json_path)
        dmm: Dmm = repository.get_instrument_by_label("dmm")
        ps: PowerSupply = repository.get_instrument_by_label("ps")

        dmm.setup()
        ps.setup()

    def runtime_verify_hw(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)

        # def setup_dut():
        #     self.dut.register_write(self.dut.REG1, self.dut.REG1_SETUP_C)
        #     self.dut.bit_write(self.dut.BIT0, self.dut.BIT_ON)

        # create_case()

        # setup_env()

        # setup_dut()

        return DEF_OK

    def get_thermal(self, degrees, label: str) -> Procedure:

        def thermal_read(step_interface: StepInterface):
            procedure, args = extract_step_interface(step_interface)

            thermal_counter = procedure.context.attribute_get("thermal_counter") or 0
            thermal_counter += 1
            procedure.context.attribute_set("thermal_counter", thermal_counter)

            RUN_FOREVER = False
            if thermal_counter > 3 and not RUN_FOREVER:
                procedure.context.attribute_set("status", "completed")
                procedure.stop()
                framework.request_procedure_delete(procedure)
                return

            procedure.context.attribute_set("status", "in_process")
            procedure.nextstate_sleep_and_repeat(1)
            return f"degrees: {degrees}"

        builder = ProcedureBuilder(f"thermal_{label}")
        builder.step_call(thermal_read)
        builder.step_call(self.runtime_demo_init_in_loop, {"max_count": 3})
        recorder_procedure = builder.generate_procedure()
        SHOULD_START = True
        if SHOULD_START:
            recorder_procedure.start()
        SHOULD_APPEND = True
        if SHOULD_APPEND:
            framework.request_procedure_append(recorder_procedure)

        return recorder_procedure

    def runtime_thermal_set(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        setpoint = args["setpoint"]
        power_supplies_list = get_station().list_power_sources()
        thermal_device = get_station().get_thermal_instrument()
        get_station().power_on()
        get_station().power_off()
        get_station().thermal_setpoint(setpoint)
        get_station().thermal_start()
        return f"thermal list:{power_supplies_list}, thermal_device:{thermal_device.get_label()}"

    def runtime_thermal_wait_for_setpoint(self, step_interface: StepInterface):
        procedure, args = extract_step_interface(step_interface)
        timeou_seconds = args["timeout_seconds"]

        # TODO fetch setpoint from thermal device
        setpoint = 12.34

        measure = get_station().thermal_get()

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
