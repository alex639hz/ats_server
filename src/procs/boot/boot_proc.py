"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils

from project.conf import DEF_PATH_CONF
from project.validation_session import ValidationSession


def runtime_boot_validator(step_interface: StepInterface):

    from procs.boot.validator_proc import (
        export_procedure as export_procedure_validator,
    )

    export_procedure_validator(set_start=True)


def runtime_boot_heartbeat(step_interface: StepInterface):

    from procs.boot.heartbeat_proc import (
        export_procedure as export_procedure_heartbeat,
    )

    export_procedure_heartbeat()


def runtime_delete_self(step_interface: StepInterface):
    """Remove the boot procedure from the framework runtime once its work is done."""
    procedure, _ = extract_step_interface(step_interface)
    framework.request_procedure_delete(procedure)
    return f"procedure deleted: {procedure.label}"


def runtime_create_session(step_interface: StepInterface):
    """Create a validation session for the boot procedure when the flag is enabled."""
    procedure, _args = extract_step_interface(step_interface)

    should_create_session = False
    if should_create_session:
        test_cases = Utils.read_json(DEF_PATH_CONF / "test_cases.json")
        session_init = {
            "label": procedure.label,
            "cases": test_cases,
            "created_at": framework.get_time_datetime(),
        }
        session = ValidationSession(session_init)
        procedure.context.attribute_set("session", session)
        return f"session_id: {session.id}"
    return None


def export_procedure(**kwargs):
    """Build the boot procedure with its steps and return the exported procedure."""
    SHOULD_ADD_HEARTBEAT = False
    builder = ProcedureBuilder("boot")
    builder.step_call(runtime_boot_heartbeat) if SHOULD_ADD_HEARTBEAT else None
    builder.step_call(runtime_boot_validator)
    builder.step_call(runtime_delete_self)
    return builder.export(**kwargs)
