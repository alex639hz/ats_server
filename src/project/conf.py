"""configuration file for the project"""

from pathlib import Path

DEF_PATH_CONF = Path("C:/Users/lab_ccd01/Desktop/ats/ats_station/configs")
DEF_PATH_SHARED = Path("C:/Users/lab_ccd01/Desktop/ats/shared")
# DEF_PATH_CONF = Path("C:/dev/ats/ats_server/configs")
# DEF_PATH_SHARED = Path("C:/dev/ats/ats_server/shared")
PATH_STATION = DEF_PATH_CONF / "station.json"
PATH_INSTRUMENTS = DEF_PATH_CONF / "instruments.json"
PATH_SESSION = DEF_PATH_CONF / "session.json"
PATH_TEMP_TESTERS = DEF_PATH_CONF / "temp_testers.json"
PATH_TESTS_SUITE = DEF_PATH_CONF / "testers.json"

# project_path = Path(__file__).parent
