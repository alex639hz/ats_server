"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from project.const import VALIDATOR_LABEL


def runtime_validator_idle(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)
    procedure.nextstate_stay(sleep_seconds=1)
    return "idle..."


def runtime_replace_steps(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)

    def runtime_test(step_interface: StepInterface):
        procedure, _ = extract_step_interface(step_interface)
        procedure.nextstate_stay(sleep_seconds=1)
        return "testing !!!!!!!!"

    builder = ProcedureBuilder("")
    builder.step_call(runtime_test)
    new_proc = builder.export(append=False)
    procedure.steps_replace(new_proc.steps_get())
    return "step replaced ???"


def export_procedure(**kwargs):
    builder = ProcedureBuilder(VALIDATOR_LABEL)
    builder.step_call(runtime_validator_idle)
    # builder.step_call(runtime_replace_steps)
    return builder.export(**kwargs)
