"""Author: Alex Zvuluny | Email: alex.639hz@gmail.com"""

from user_script import DutTest
from ats_engine.framework import framework

config = {
    "phase": "A0",
    "phases": ["A0", "A1", "A2"],
    "heartbeat_enable": True,  # start the is_alive heartbeat procedure (project/procs/is_alive.py)
}


project = DutTest(config)

try:

    framework.wait_shutdown()

except KeyboardInterrupt:
    framework.call_shutdown(" ----- KeyboardInterrupt ----- ")
except Exception as err:
    msg = f" ----- Main EXCEPTION: Error: {err}"
    print(f"main error: {msg}")
