"""Store every log record as a single document in the MongoDB 'log' collection."""

import atexit
import logging
import queue
import time
from datetime import datetime, timezone
from logging.handlers import QueueHandler, QueueListener

from bson.errors import BSONError
from ats_engine.db import database
from ats_engine.utils import Utils
from project.conf import DEF_PATH_CONF_STATION

DEF_DB_COL_LOG = "log"
RETRY_SECONDS = 30  # pause after a db failure; logs in this window are dropped


class MongoLogHandler(logging.Handler):
    def __init__(self, station_id: str):
        super().__init__(logging.INFO)
        self.station_id = station_id
        self._index_ready = False
        self._retry_at = 0.0

    def emit(self, record: logging.LogRecord):
        if time.monotonic() < self._retry_at:
            return
        doc = {
            "station_id": self.station_id,
            "time": datetime.fromtimestamp(record.created, timezone.utc),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        params = getattr(record, "params", None)
        if params is not None:
            doc["params"] = params
        try:
            if not self._index_ready:
                database.create_index(DEF_DB_COL_LOG, "station_id")
                self._index_ready = True
            try:
                database.insert_one(DEF_DB_COL_LOG, doc)
            except (BSONError, OverflowError):
                # params hold a value Mongo cannot store: keep it as text
                doc["params"] = repr(params)
                database.insert_one(DEF_DB_COL_LOG, doc)
        except Exception as err:
            self._retry_at = time.monotonic() + RETRY_SECONDS
            # print, not logger: logging here would feed back into this handler
            print(f"mongo log not saved, retry in {RETRY_SECONDS}s: {err}")


def start_mongo_log() -> QueueListener:
    """Attach the Mongo log to the root logger, writing from its own thread."""
    station_id = Utils.read_json(DEF_PATH_CONF_STATION)["station_id"]
    log_queue: queue.Queue = queue.Queue()
    queue_handler = QueueHandler(log_queue)
    listener = QueueListener(log_queue, MongoLogHandler(station_id))
    listener.start()
    logging.getLogger().addHandler(queue_handler)

    def stop():
        logging.getLogger().removeHandler(queue_handler)
        listener.stop()  # flush pending records

    atexit.register(stop)
    return listener
