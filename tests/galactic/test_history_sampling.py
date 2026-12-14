"""Build the galactic history code once and check it on synthetic input."""

from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def probe(tmp_path_factory):
    build = tmp_path_factory.mktemp("history")
    sources = [
        "tests/galactic/history_sampling_probe.cpp",
        "src/sim/galactic/history.cpp",
        "src/sim/galactic/encoding.cpp",
        "src/script/numeric/binary64.cpp",
    ]
    sources = [str(ROOT / path) for path in sources]
    include = str(ROOT / "include")
    if sys.platform == "win32":
        exe = build / "history.exe"
        command = ["cl", "/nologo", "/std:c++20", "/EHsc", "/utf-8", "/Gy",
                   "/I" + include, *sources, "/Fe:" + str(exe),
                   "/link", "/OPT:REF"]
    else:
        exe = build / "history"
        command = ["g++", "-std=c++20", "-ffunction-sections", "-I", include,
                   *sources, "-Wl,--gc-sections", "-o", str(exe)]
    subprocess.run(command, cwd=build, check=True, timeout=180)
    return exe


def observe(probe, tick, available=True):
    output = subprocess.check_output(
        [str(probe), str(tick), str(int(available))], text=True, timeout=5,
    )
    return [int(value) for value in output.split()]


@pytest.mark.parametrize("tick", [0, 1, 2, 30, 60])
def test_sample_reads_once_and_keeps_frame(probe, tick):
    assert observe(probe, tick) == [1, 1, 1, tick]


@pytest.mark.parametrize("tick", [3, 29, 31, 59])
def test_skipped_tick_avoids_actor_lookup(probe, tick):
    assert observe(probe, tick) == [0, 0, 0]


def test_missing_inputs_prevent_archive_entry(probe):
    assert observe(probe, 30, available=False) == [1, 1, 0]
