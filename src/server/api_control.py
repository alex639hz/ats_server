"""Station control API router: power, start and stop procedures.

Routes:
    GET  /station/on                       power on the station
    POST /station/start-validate           run the tests listed in configs/session.json
                                           in the validator procedure
    POST /station/stop/{label}             stop (halt) a procedure
"""

import logging
import threading

from fastapi import APIRouter, HTTPException

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from ats_engine.utils import Utils
from project.conf import PATH_TESTS_SUITE
from project.const import DEF_OK, VALIDATOR_LABEL
from project.station import get_station
from procs.boot.validator_proc import export_procedure as export_validator
from server.testers import get_tester

logger = logging.getLogger("[control_api]")

control_api = APIRouter(prefix="/station", tags=["station control"])

# the last validator this API created
_validator: Procedure | None = None
_validator_lock = threading.Lock()


def _procedure(label: str) -> Procedure:
    try:
        return framework.get_procedure_by_label(label)
    except (KeyError, IndexError):
        raise HTTPException(status_code=404, detail=f"procedure '{label}' not found")


@control_api.get("/on")
def station_power_on():
    try:
        get_station().power_on()
        return "Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)"
    except Exception as err:
        logger.error(f"{err}")
        raise HTTPException(status_code=500, detail="station.power_on() failed")


def _read_test_names() -> list[str]:
    """Return the 'test' value of every element in configs/session.json, in order."""
    try:
        names = [item["test"] for item in Utils.read_json(PATH_TESTS_SUITE)]
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="session.json not found")
    except (OSError, ValueError, KeyError, TypeError) as err:
        logger.error(f"session.json not readable: {err}")
        raise HTTPException(status_code=500, detail="session.json not readable")

    if not names:
        raise HTTPException(status_code=400, detail="session.json has no tests")
    return names


@control_api.post("/start-validate")
def procedure_start():
    """Build the validator procedure from the listed tests, append it and start it."""
    global _validator

    # every test is loaded before anything is queued: one bad entry starts nothing
    tester_procs = [
        get_tester(test_name).export_procedure() for test_name in _read_test_names()
    ]

    # the lock and _validator also cover a validator that is queued but not yet
    # appended; appending a second one would raise on the engine thread
    with _validator_lock:
        if _validator is not None:
            if not _validator.is_halted():
                raise HTTPException(
                    status_code=409, detail="validator is already running"
                )
            # stopped or completed: remove it first (skipped if already removed)
            framework.request_procedure_delete(_validator)
        _validator = export_validator(tester_procs)  # appends and starts

    return DEF_OK


# TODO this api should stop specific procedure named VALIDATOR_LABEL
@control_api.post("/stop/{label}")
def procedure_stop(label: str):
    _procedure(label).push_stop_request()
    return {"label": label, "request": "stop"}
