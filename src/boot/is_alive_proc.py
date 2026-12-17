"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

import logging
from pathlib import Path

from ats_engine.constants import DEF_DB_COL_RUNTIME
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils
from ats_engine.db import database

from project.conf import DEF_PATH_CONF_STATION

PROCEDURE_LABEL = "heartbeat"
HEARTBEAT_SECONDS = 1.0
config_path = DEF_PATH_CONF_STATION
config = Utils.read_json(config_path)
station_id = config["station_id"]


def runtime_heartbeat(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)
    count = procedure.context.attribute_get("alive_count", 0) + 1
    procedure.context.attribute_set("alive_count", count)

    start_time = procedure.framework.context.attribute_get("start_time")
    ping_time = procedure.framework.get_time_datetime()
    try:
        # one document per station; create it on first ping if it does not exist yet
        database.update_one(
            DEF_DB_COL_RUNTIME,
            {"_id": station_id},
            {
                "station_id": station_id,
                "start_time": start_time,
                "last_ping": ping_time,
            },
            upsert=True,
        )
        pass
    except Exception as err:
        procedure.log_err(f"is_alive: last_ping not saved: {err}")

    # repeat this step forever, once per HEARTBEAT_SECONDS
    procedure.nextstate_sleep_and_repeat(HEARTBEAT_SECONDS)
    return f"alive: {ping_time.isoformat()} (count={count})"


def export_procedure() -> Procedure:
    builder = ProcedureBuilder(PROCEDURE_LABEL)
    builder.step_call(runtime_heartbeat)
    return builder.generate_procedure()
