"""Station monitor API router: read-only station run-time data.

Routes:
    GET /station/context                     the framework context
    GET /station/procedures                  every procedure with its run state
    GET /station/procedures/{label}          one procedure's run state
    GET /station/procedures/{label}/context  one procedure's context
    GET /station/validator                   true if the validator procedure is on (running)
"""

import json
import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from project.const import VALIDATOR_LABEL

logger = logging.getLogger("[monitor_api]")

monitor_api = APIRouter(prefix="/station", tags=["station monitor"])


def _json_safe(data: Any) -> Any:
    # contexts can hold any object; values JSON cannot encode are sent as str
    return json.loads(json.dumps(data, default=str))


def get_procedure_or_except(label: str) -> Procedure:
    try:
        return framework.get_procedure_by_label(label)
    except (KeyError, IndexError):
        raise HTTPException(status_code=404, detail=f"procedure '{label}' not found")


def _state(procedure: Procedure) -> dict[str, Any]:
    try:
        active_step = procedure.get_active_step().label
    except IndexError:
        active_step = None
    return {
        "label": procedure.label,
        "is_running": procedure.is_running(),
        "is_halted": procedure.is_halted(),
        "active_step": active_step,
    }


@monitor_api.get("/context")
def framework_context():
    return _json_safe(framework.context.get_context())


@monitor_api.get("/procedures")
def procedure_list():
    # copy: the engine thread may append or delete while this reads
    return [_state(p) for p in list(framework._procedure_list)]


@monitor_api.get("/procedures/{label}")
def procedure_state(label: str):
    return _state(get_procedure_or_except(label))


@monitor_api.get("/procedures/{label}/context")
def procedure_context(label: str):
    return _json_safe(get_procedure_or_except(label).context.get_context())


@monitor_api.get("/validator")
def validator_is_on() -> bool:
    """Return true while a validator procedure exists and is not halted."""
    if not framework.is_procedure_exist("validator"):
        return False
    return not get_procedure_or_except("validator").is_halted()
