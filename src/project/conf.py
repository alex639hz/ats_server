"""configuration file for the project"""

from pathlib import Path

DEF_PATH_CONF = Path("C:/Users/lab_ccd01/Desktop/ats/ats_server/configs")
DEF_PATH_SHARED = Path("C:/Users/lab_ccd01/Desktop/ats/shared")
# DEF_PATH_CONF = Path("C:/dev/ats/ats_server/configs")
# DEF_PATH_SHARED = Path("C:/dev/ats/ats_server/shared")
DEF_PATH_CONF_STATION = DEF_PATH_CONF / "station.json"
DEF_PATH_CONF_PROJECT = DEF_PATH_CONF / "project.json"
DEF_PATH_CONF_INSTRUMENTS = DEF_PATH_CONF / "instruments.json"
DEF_PATH_CONF_SESSION = DEF_PATH_CONF / "session.json"
DEF_PATH_CONF_NEW_TESTS = DEF_PATH_CONF / "new_tests.json"
DEF_PATH_CONF_RUN_TEST = DEF_PATH_CONF / "run_test.json"

# project_path = Path(__file__).parent
