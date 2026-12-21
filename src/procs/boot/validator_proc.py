"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface


def runtime_validator(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)
    procedure.nextstate_wait_and_next(1)
    return "validating..."


def export_procedure(**kwargs):
    builder = ProcedureBuilder("validator")
    builder.step_call(runtime_validator)
    return builder.export(**kwargs)
