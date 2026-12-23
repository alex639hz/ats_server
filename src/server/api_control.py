"""Station control API router: power, start and stop procedures.

Routes:
    GET  /station/on                       power on the station
    POST /station/start-validate           run the tests listed in configs/testers.json
                                           in the validator procedure
    POST /station/stop/{label}             stop (halt) a procedure
"""

import logging

from fastapi import APIRouter, HTTPException

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.utils import Utils
from project.conf import PATH_TESTS_SUITE
from project.const import DEF_OK, VALIDATOR_LABEL
from project.station import station
from server.testers import load_tester

logger = logging.getLogger("[control_api]")

control_api = APIRouter(prefix="/station", tags=["station control"])


def _procedure(label: str) -> Procedure:
    try:
        return framework.procedure_get_by_label(label)
    except (KeyError, IndexError):
        raise HTTPException(status_code=404, detail=f"procedure '{label}' not found")


@control_api.get("/on")
def station_power_on():
    try:
        station.power_on()
        return "Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)"
    except Exception as err:
        logger.error(f"{err}")
        raise HTTPException(status_code=500, detail="station.power_on() failed")


def _read_test_names() -> list[str]:
    """Return the 'test' value of every element in configs/testers.json, in order."""
    try:
        names = [item["test"] for item in Utils.read_json(PATH_TESTS_SUITE)]
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="testers.json not found")
    except (OSError, ValueError, KeyError, TypeError) as err:
        logger.error(f"testers.json not readable: {err}")
        raise HTTPException(status_code=500, detail="testers.json not readable")

    if not names:
        raise HTTPException(status_code=400, detail="testers.json has no tests")
    return names


@control_api.post("/start-validate")
def procedure_start():
    """Load the steps of every listed test into the validator procedure and start it."""
    validator_proc = _procedure(VALIDATOR_LABEL)

    # every test is loaded before anything is queued: one bad entry starts nothing
    builder = ProcedureBuilder(validator_proc.label)
    for test_name in _read_test_names():
        builder.insert_procedure(load_tester(test_name))
    tests_proc = builder.generate_procedure()

    # both requests are queued, and applied in this order on the engine thread
    framework.request_procedure_replace_steps(tests_proc, validator_proc.label)
    validator_proc.push_start_request()
    return DEF_OK


# TODO this api should stop specific procedure named VALIDATOR_LABEL
@control_api.post("/stop/{label}")
def procedure_stop(label: str):
    _procedure(label).push_stop_request()
    return {"label": label, "request": "stop"}
