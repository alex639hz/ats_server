"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

import logging

from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface

# from ats_engine.utils import Utils
from dut.dut_types import *
from project.conf import DEF_OK
from project.station import get_station

# from dut.dut_a import
logger = logging.getLogger("[user]")

USE_CORNER = False


# class ExampleUsbTx10Ghz:

PROCEDURE_NAME = "usb_tx_10G"


def runtime_dut_activate(step_interface: StepInterface):
    procedure, args = extract_step_interface(step_interface)
    get_station().dut.activate(get_station().dut.activation_map.ACTIVATE_USBTX_10GHZ)
    return DEF_OK


def runtime_dut_test(step_interface: StepInterface):
    procedure, args = extract_step_interface(step_interface)
    return DEF_OK


def runtime_dut_test_example(step_interface: StepInterface):
    procedure, args = extract_step_interface(step_interface)
    counter = procedure.context.attribute_get("counter", 0)
    counter = counter + 1
    procedure.context.attribute_set("counter", counter)
    session = procedure.context.attribute_get("session", {})
    sleep_seconds = 3
    max_count = 5

    result = {"param_a": 102.5}

    operations = ["forever", "count"]
    operation = operations[1]
    should_repeat = (
        operation == "forever" or operation == "count" and counter < max_count
    )

    msg = f"counter: {counter}"
    if should_repeat:
        procedure.nextstate_sleep_and_repeat(sleep_seconds)
    else:
        msg = f"completed: {counter}"
        procedure.nextstate_exit()

    return msg


def runtime_read_scope(step_interface: StepInterface):
    procedure, args = extract_step_interface(step_interface)
    scope: Scope = get_station().inst.get_instrument_by_label("scope")
    scope.setup()
    scope.get_waveform_auto()


def export_procedure():
    build = ProcedureBuilder(PROCEDURE_NAME)

    build.step_call(runtime_dut_activate)
    build.step_call(runtime_read_scope)
    build.step_call(runtime_dut_test)

    dut_test_proc = build.export(append=False)
    return dut_test_proc
