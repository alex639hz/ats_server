"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from instrument_api import routerInstrument
from mongo_log import start_mongo_log
from user_script import UserScritpt
from ats_engine.framework import framework
from procs.boot_proc import export_procedure as export_procedure_boot

start_mongo_log()

framework.api_router_add(routerInstrument)

boot_proc = export_procedure_boot()

framework.procedure_append(boot_proc)

UserScritpt()

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
