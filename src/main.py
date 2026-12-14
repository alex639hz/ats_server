"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from ats_engine.framework import framework
from server.instrument_api import routerInstrument
from project.mongo_log import start_mongo_log
from procs.usr.usb_tx_10ghz import ExampleUsbTx10Ghz
from procs.boot_proc import export_boot_procedure

LOG_MONGO_ENABLE = False
if LOG_MONGO_ENABLE:
    start_mongo_log()

framework.api_router_add(routerInstrument)

export_boot_procedure()

ExampleUsbTx10Ghz()

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
