"""Station control API router: power, load, start and stop procedures.

Routes:
    GET  /station/on                       power on the station
    POST /station/load_tests               save the posted array of test objects to configs/run_test.json
                                           (written to new_tests.json, then renamed atomically)
    POST /station/procedures/{label}/start start (resume) a procedure
    POST /station/procedures/{label}/stop  stop (halt) a procedure
"""

import json
import logging
import os
from typing import Any

from fastapi import APIRouter, Body, HTTPException

from ats_engine.framework import framework
from ats_engine.procedure import Procedure
from project.conf import DEF_PATH_CONF_NEW_TESTS, DEF_PATH_CONF_RUN_TEST
from project.station import station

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


@control_api.post("/load_tests")
def load_tests(tests: list[dict[str, Any]] = Body(...)):
    """Save the posted array of test objects as configs/run_test.json."""
    try:
        DEF_PATH_CONF_NEW_TESTS.parent.mkdir(parents=True, exist_ok=True)
        with open(DEF_PATH_CONF_NEW_TESTS, "w", encoding="utf-8") as f:
            json.dump(tests, f, indent=4)
            f.flush()
            os.fsync(f.fileno())

        # atomic on the same volume; replaces run_test.json if it exists
        os.replace(DEF_PATH_CONF_NEW_TESTS, DEF_PATH_CONF_RUN_TEST)

    except (OSError, TypeError, ValueError) as err:
        logger.error(f"run_test.json not written: {err}")
        raise HTTPException(status_code=500, detail="run_test.json not written")
    return {"saved": len(tests), "path": str(DEF_PATH_CONF_RUN_TEST)}


@control_api.post("/start/{label}")
def procedure_start(label: str):
    # queued to the engine thread, which applies it on its next loop
    _procedure(label).push_start_request()
    return {"label": label, "request": "start"}


@control_api.post("/stop/{label}")
def procedure_stop(label: str):
    _procedure(label).push_stop_request()
    return {"label": label, "request": "stop"}
