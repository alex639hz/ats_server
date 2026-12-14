"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils

from project.conf import DEF_PATH_CONF
from project.validation_session import ValidationSession


def runtime_boot_is_alive(step_interface: StepInterface):

    SHOULD_BOOT_HEARTBEAT = False
    if SHOULD_BOOT_HEARTBEAT:
        from procs.is_alive_proc import export_procedure

        procedure = export_procedure().start()
        framework.procedure_append(procedure)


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


def export_boot_procedure():
    """Build the boot procedure with its steps and return the exported procedure."""
    builder = ProcedureBuilder("boot")
    builder.step_call(runtime_boot_is_alive)
    builder.step_call(runtime_create_session)
    return builder.export()
