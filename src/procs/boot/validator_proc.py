"""Validator procedure: runs the steps of the requested testers, then removes itself.

Built on demand by POST /station/start-validate.
"""

from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from project.const import VALIDATOR_LABEL


def runtime_validator_complete(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)
    procedure.nextstate_complete()
    return "validation completed"


def export_procedure(tester_procs: list[Procedure], **kwargs):
    builder = ProcedureBuilder(VALIDATOR_LABEL)
    for tester_proc in tester_procs:
        builder.insert_procedure(tester_proc)
    builder.step_call(runtime_validator_complete)
    return builder.export(**kwargs)
