from ats_engine.framework import framework
from server.api_config import config_api
from server.api_control import control_api
from server.api_monitor import monitor_api
from project.mongo_log import start_mongo_log
from procs.boot.boot_proc import export_procedure as export_proc_boot

LOG_MONGO_ENABLE = False
if LOG_MONGO_ENABLE:
    start_mongo_log()

framework.api_router_add(config_api)
framework.api_router_add(control_api)
framework.api_router_add(monitor_api)

export_proc_boot()

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
