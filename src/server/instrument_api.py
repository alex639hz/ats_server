"""Instruments API router.

Routes:
    GET /instruments    return the content of configs/instruments.json
"""

import logging

from fastapi import APIRouter, HTTPException

from ats_engine.utils import Utils
from project.conf import DEF_PATH_CONF_INSTRUMENTS
from project.station import station

logger = logging.getLogger("[user]")

routerInstrument = APIRouter(prefix="/instruments", tags=["instruments"])


@routerInstrument.get("")
def instrument_list():
    # read on every request, so edits to the file show without a restart
    try:
        return Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="instruments.json not found")
    except (OSError, ValueError) as err:
        logger.error(f"instruments.json not readable: {err}")
        raise HTTPException(status_code=500, detail="instruments.json not readable")


@routerInstrument.get("/on")
def instrument_list_test():
    # read on every request, so edits to the file show without a restart
    try:
        station.power_on()
        return "Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)"
    except Exception as err:
        logger.error(f"{err}")
        raise HTTPException(status_code=500, detail="station.power_on() failed")
