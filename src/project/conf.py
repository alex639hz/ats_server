"""configuration file for the project"""

from pathlib import Path

DEF_PATH_CONF = Path("C:/Users/lab_ccd01/Desktop/ats/ats_server/configs")
DEF_PATH_CONF_STATION = DEF_PATH_CONF / "station.json"
DEF_PATH_CONF_INSTRUMENTS = DEF_PATH_CONF / "instruments.json"

project_path = Path(__file__).parent
