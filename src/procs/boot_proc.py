"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface
from ats_engine.framework import framework


def boot_is_alive(step_interface: StepInterface):

    SHOULD_BOOT_HEARTBEAT = True
    if SHOULD_BOOT_HEARTBEAT:
        from procs.is_alive_proc import export_procedure

        procedure = export_procedure().start()
        framework.procedure_append(procedure)


def export_procedure() -> Procedure:
    builder = ProcedureBuilder("boot")
    builder.step_call(boot_is_alive)
    return builder.generate_procedure().start()
