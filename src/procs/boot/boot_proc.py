"""Heartbeat procedure: logs an 'alive' message at a fixed interval while the engine runs."""

import socket

from ats_engine.db import database
from ats_engine.framework import framework
from ats_engine.procedure_builder import ProcedureBuilder
from ats_engine.types import StepInterface, extract_step_interface
from ats_engine.utils import Utils

from project.conf import DEF_DB_COL_STATION, DEF_PATH_CONF, PATH_STATION
from project.station import Station, set_station
from project.validation_session import ValidationSession


def runtime_station_config(step_interface: StepInterface):
    """Load this machine's station config: from the db, else from station.json."""
    procedure, _ = extract_step_interface(step_interface)
    station_name = socket.gethostname()

    config: dict | None = None
    db_available = True
    try:
        config = database.find_one(DEF_DB_COL_STATION, {"_id": station_name})
        source = f"db collection: {DEF_DB_COL_STATION}"
    except Exception as err:
        db_available = False
        procedure.log_err(f"failed to fetch station config from DB: {err}")

    if not config:
        config = Utils.read_json(PATH_STATION)
        source = str(PATH_STATION)
        if isinstance(config, dict):
            station_name_json = config["station_name"]
            SHOULD_VALIDATE_STATION_NAME = False
            if SHOULD_VALIDATE_STATION_NAME:
                if station_name_json != station_name:
                    procedure.log_err(f"incorrect station_name in {PATH_STATION}")
                    config = None

            if db_available and isinstance(config, dict):
                try:
                    database.update_one(
                        DEF_DB_COL_STATION,
                        {"_id": station_name},
                        {"station_name": station_name, **config},
                        upsert=True,
                    )
                except Exception as err:
                    procedure.log_err(f"failed to save station config to DB: {err}")

    if isinstance(config, dict):
        config["station_name"] = station_name
        framework.context.attribute_set("station_config", config)
        set_station(Station(config))
        return f"station config of '{station_name}' loaded from {source}"


def runtime_boot_heartbeat(step_interface: StepInterface):

    from procs.boot.heartbeat_proc import (
        export_procedure as export_procedure_heartbeat,
    )

    export_procedure_heartbeat()


def runtime_delete_self(step_interface: StepInterface):
    """Remove the boot procedure from the framework runtime once its work is done."""
    procedure, _ = extract_step_interface(step_interface)
    framework.request_procedure_delete(procedure)
    return f"procedure deleted: {procedure.label}"


def runtime_create_session(step_interface: StepInterface):
    """Create a validation session for the boot procedure when the flag is enabled."""
    procedure, _args = extract_step_interface(step_interface)

    should_create_session = False
    if should_create_session:
        test_cases = Utils.read_json(DEF_PATH_CONF / "test_cases.json")
        session_init = {
            "label": procedure.label,
            "cases": test_cases,
            "created_at": framework.get_time_datetime(),
        }
        session = ValidationSession(session_init)
        procedure.context.attribute_set("session", session)
        return f"session_id: {session.id}"
    return None


def export_procedure(**kwargs):
    """Build the boot procedure with its steps and return the exported procedure."""
    builder = ProcedureBuilder("boot")
    builder.step_call(runtime_station_config)
    builder.step_call(runtime_boot_heartbeat)
    return builder.export(**kwargs)
