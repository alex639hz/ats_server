"""Tests for Station.load_test_script_from_fs."""

import importlib
import sys

import pytest

import procs.testers
from project.station import Station


@pytest.fixture
def station():
    # skip __init__: it needs the instrument config, which this method never uses
    return object.__new__(Station)


@pytest.fixture
def testers_dir(tmp_path, monkeypatch):
    """Make procs.testers import from an empty temporary folder."""
    monkeypatch.setattr(procs.testers, "__path__", [str(tmp_path)])
    before = set(sys.modules)
    importlib.invalidate_caches()
    yield tmp_path
    for name in set(sys.modules) - before:
        if name.startswith("procs.testers."):
            del sys.modules[name]
            procs.testers.__dict__.pop(name.rpartition(".")[2], None)


def test_returns_the_imported_module(station, testers_dir):
    (testers_dir / "good_proc.py").write_text("VALUE = 42\n")

    module = station.load_test_script_from_fs("good_proc")

    assert module.__name__ == "procs.testers.good_proc"
    assert module.VALUE == 42


@pytest.mark.parametrize("test_name", ["", "../secret", "os.path", "a-b", None, 5])
def test_rejects_invalid_name(station, test_name):
    with pytest.raises(Exception, match="invalid test"):
        station.load_test_script_from_fs(test_name)


def test_missing_script(station, testers_dir):
    with pytest.raises(Exception, match="test 'nope' not found"):
        station.load_test_script_from_fs("nope")


@pytest.mark.parametrize(
    "source",
    [
        "import no_such_dependency\n",  # missing import inside the script
        "def broken(:\n",  # syntax error
        "raise RuntimeError('boom')\n",  # fails while importing
    ],
)
def test_broken_script(station, testers_dir, caplog, source):
    (testers_dir / "bad_proc.py").write_text(source)

    with pytest.raises(Exception, match="test 'bad_proc' failed to load"):
        station.load_test_script_from_fs("bad_proc")

    assert "test 'bad_proc' failed to load" in caplog.text
