"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from server.instrument_api import routerInstrument
from project.mongo_log import start_mongo_log
from user_script import UserScritpt
from ats_engine.framework import framework
from procs.boot_proc import export_boot_procedure

start_mongo_log()

framework.api_router_add(routerInstrument)

boot_proc = export_boot_procedure()

UserScritpt()

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
