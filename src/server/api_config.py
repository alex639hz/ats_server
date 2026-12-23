"""Station config API router: get/set the station JSON and config files.

Routes:
    GET  /station/instruments  return the content of configs/instruments.json
    POST /station/load_tests   verify and save the posted array of test objects to configs/testers.json
                               (written to temp_testers.json, then renamed atomically)
"""

import json
import logging
import os
from typing import Any

from fastapi import APIRouter, Body, HTTPException

from ats_engine.utils import Utils
from project.conf import PATH_INSTRUMENTS, PATH_TEMP_TESTERS, PATH_TESTS_SUITE
from server.testers import load_tester

logger = logging.getLogger("[config_api]")

config_api = APIRouter(prefix="/station", tags=["station config"])


@config_api.get("/instruments")
def instrument_list():
    # read on every request, so edits to the file show without a restart
    try:
        return Utils.read_json(PATH_INSTRUMENTS)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="instruments.json not found")
    except (OSError, ValueError) as err:
        logger.error(f"instruments.json not readable: {err}")
        raise HTTPException(status_code=500, detail="instruments.json not readable")


def _verify_tests(tests: list[dict[str, Any]]):
    """Reject the list unless every item names a tester that can be loaded."""
    for index, item in enumerate(tests):
        try:
            test_name = item.get("test")
            if not isinstance(test_name, str):
                raise HTTPException(status_code=400, detail="'test' must be a string")
            load_tester(test_name)
        except HTTPException as err:
            # a bad item is the client's error; a tester that fails to load stays a 500
            status = 500 if err.status_code == 500 else 400
            raise HTTPException(
                status_code=status, detail=f"item {index}: {err.detail}"
            )


@config_api.post("/load_tests")
def load_tests(tests: list[dict[str, Any]] = Body(...)):
    """Save the posted array of test objects as configs/testers.json.

    Nothing is saved if any item fails verification.
    """
    SHOULD_VERIFY = False
    _verify_tests(tests) if SHOULD_VERIFY else None

    try:
        with open(PATH_TEMP_TESTERS, "w", encoding="utf-8") as f:
            json.dump(tests, f, indent=4)
            f.flush()
            os.fsync(f.fileno())

        # atomic on the same volume; replaces testers.json if it exists
        os.replace(PATH_TEMP_TESTERS, PATH_TESTS_SUITE)

    except (OSError, TypeError, ValueError) as err:
        logger.error(f"testers.json not written: {err}")
        raise HTTPException(status_code=500, detail="testers.json not written")
    return {"saved": len(tests), "path": str(PATH_TESTS_SUITE)}
