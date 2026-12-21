"""Station config API router: get/set the station JSON and config files.

Routes:
    GET  /station    return the content of configs/instruments.json
"""

import logging

from fastapi import APIRouter, HTTPException

from ats_engine.utils import Utils
from project.conf import DEF_PATH_CONF_INSTRUMENTS

logger = logging.getLogger("[config_api]")

config_api = APIRouter(prefix="/station", tags=["station config"])


@config_api.get("/instruments")
def instrument_list():
    # read on every request, so edits to the file show without a restart
    try:
        return Utils.read_json(DEF_PATH_CONF_INSTRUMENTS)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="instruments.json not found")
    except (OSError, ValueError) as err:
        logger.error(f"instruments.json not readable: {err}")
        raise HTTPException(status_code=500, detail="instruments.json not readable")
