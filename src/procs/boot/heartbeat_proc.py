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

from project.conf import DEF_PATH_CONF_STATION

PROCEDURE_LABEL = "heartbeat"
HEARTBEAT_SECONDS = 1.0
VALIDATOR_LABEL = "validator"
config_path = DEF_PATH_CONF_STATION
config = Utils.read_json(config_path)
station_id = config["station_id"]


def _is_validating() -> bool | str:
    """True while the validator procedure runs: the station is in processing mode."""
    try:

        validator_procedure = framework.procedure_get_by_label(VALIDATOR_LABEL)
        is_running = validator_procedure.is_running()
        steps_count = len(validator_procedure.steps_get())

        return is_running and steps_count > 1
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
