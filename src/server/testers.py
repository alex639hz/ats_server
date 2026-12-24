"""Loading of the tester modules in procs/testers, shared by the config and control APIs."""

import importlib
import logging

from fastapi import HTTPException

from ats_engine.procedure import Procedure

logger = logging.getLogger("[testers]")


def get_tester(test_name: str):
    """Import procs/testers/<test_name>.py and return the procedure built by its export_procedure()."""
    # a bare module name only, so testers.json cannot import anything outside procs/testers
    if not isinstance(test_name, str) or not test_name.isidentifier():
        raise HTTPException(status_code=400, detail=f"invalid test '{test_name}'")

    module_name = f"procs.testers.{test_name}"
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError as err:
        if err.name == module_name:
            raise HTTPException(status_code=404, detail=f"test '{test_name}' not found")
        logger.error(f"test '{test_name}' failed to load: {err}")
        raise HTTPException(
            status_code=500, detail=f"test '{test_name}' failed to load"
        )
    except Exception as err:
        logger.error(f"test '{test_name}' failed to load: {err}")
        raise HTTPException(
            status_code=500, detail=f"test '{test_name}' failed to load"
        )
