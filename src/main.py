"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from ats_engine.framework import framework
from server.instrument_api import routerInstrument
from server.station_api import station_api as routerStation
from project.mongo_log import start_mongo_log
from proc.usb_tx_10ghz_proc import ExampleUsbTx10Ghz
from boot.boot_proc import export_boot_procedure

LOG_MONGO_ENABLE = False
if LOG_MONGO_ENABLE:
    start_mongo_log()

framework.api_router_add(routerInstrument)
framework.api_router_add(routerStation)

export_boot_procedure()

test = ExampleUsbTx10Ghz()
proc = test.export()
framework.procedure_append(proc)

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
