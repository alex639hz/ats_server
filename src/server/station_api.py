"""Instruments API router.

Routes:
    GET  /station             return the content of configs/instruments.json
    GET  /station/on          power on the station
    POST /station/load_tests  save the posted array of test objects to configs/run_test.json
                              (written to new_tests.json, then renamed atomically)
"""

import json
import logging
import os
from typing import Any

from fastapi import APIRouter, Body, HTTPException

from ats_engine.utils import Utils
from project.conf import (
    DEF_PATH_CONF_INSTRUMENTS,
    DEF_PATH_CONF_NEW_TESTS,
    DEF_PATH_CONF_RUN_TEST,
)
from project.station import station
from ats_engine.framework import framework

logger = logging.getLogger("[station_api]")

station_api = APIRouter(prefix="/station", tags=["station"])


@station_api.get("")
def instrument_list():

    try:
        return Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="instruments.json not found")
    except (OSError, ValueError) as err:
        logger.error(f"instruments.json not readable: {err}")
        raise HTTPException(status_code=500, detail="instruments.json not readable")


@station_api.get("/on")
def instrument_list_test():
    # read on every request, so edits to the file show without a restart
    try:
        station.power_on()
        return "Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)"
    except Exception as err:
        logger.error(f"{err}")
        raise HTTPException(status_code=500, detail="station.power_on() failed")


@station_api.post("/load_tests")
def load_tests(tests: list[dict[str, Any]] = Body(...)):
    """Save the posted array of test objects as configs/run_test.json.

    The array is written to new_tests.json first, then renamed to run_test.json,
    so a reader of run_test.json sees either the old file or the complete new one,
    never a half-written file.
    """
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
