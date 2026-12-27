"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

import logging
from pathlib import Path

from ats_engine.constants import DEF_DB_COL_RUNTIME
from ats_engine.procedure import Procedure
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils
from ats_engine.db import database
from ats_engine.framework import framework

from project.conf import PATH_STATION
from project.const import VALIDATOR_LABEL

PROCEDURE_LABEL = "heartbeat"
HEARTBEAT_SECONDS = 1.0

config_path = PATH_STATION
config = Utils.read_json(config_path)
station_id = config["station_id"]


def _is_validating() -> bool | str:
    """True while a validator procedure exists and is not halted: processing mode."""
    try:
        # not is_running(): that is False while a step sleeps
        return (
            framework.is_procedure_exist(VALIDATOR_LABEL)
            and not framework.get_procedure_by_label(VALIDATOR_LABEL).is_halted()
        )
    except Exception as err:
        return f"{err}"


def runtime_heartbeat(step_interface: StepInterface):
    procedure, _ = extract_step_interface(step_interface)
    count = procedure.context.attribute_get("alive_count", 0) + 1
    procedure.context.attribute_set("alive_count", count)

    start_time = framework.context.attribute_get("start_time")
    ping_time = framework.get_time_datetime()
    is_validating = _is_validating()
    try:
        # one document per station; create it on first ping if it does not exist yet
        database.update_one(
            DEF_DB_COL_RUNTIME,
            {"_id": station_id},
            {
                "station_id": station_id,
                "station": config,  # full contents of station.json
                "start_time": start_time,
                "last_ping": ping_time,
                "is_validating": is_validating,
            },
            upsert=True,
        )
        pass
    except Exception as err:
        procedure.log_err(f"is_alive: last_ping not saved: {err}")

    # repeat this step forever, once per HEARTBEAT_SECONDS
    procedure.nextstate_sleep_and_repeat(HEARTBEAT_SECONDS)
    return f"alive: {ping_time.isoformat()} (count={count})"


def export_procedure(**kwargs):
    builder = ProcedureBuilder(PROCEDURE_LABEL)
    builder.step_call(runtime_heartbeat)
    return builder.export(**kwargs)
