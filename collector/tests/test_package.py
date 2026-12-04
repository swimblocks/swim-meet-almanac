import pytest

import almanac_collector
from almanac_collector import cli


def test_version_is_exposed():
    assert almanac_collector.__version__ == "0.1.0"


def test_cli_prints_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == "almanac-collector 0.1.0"
