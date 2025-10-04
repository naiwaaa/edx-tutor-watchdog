from typing import List

import pytest
from pytest_mock import MockerFixture

from click.testing import CliRunner

from tutor import env as tutor_env  # type: ignore
from tutor import utils
from tutor.commands.context import Context  # type: ignore

from tutor_watchdog import plugin


def test_plugin() -> None:
    plugin.patches()


@pytest.mark.parametrize(
    "commands",
    [
        ["start"],
        ["start", "-d"],
        ["stop"],
        ["reboot"],
        ["reboot", "-d"],
        ["logs"],
        ["logs", "-f"],
        ["logs", "--tail", "3"],
        ["logs", "--follow", "--tail", "3", "grafana"],
    ],
)
def test_cli(mocker: MockerFixture, commands: List[str]) -> None:
    mocked_pathjoin = mocker.patch.object(tutor_env, "pathjoin")
    mocked_docker_compose = mocker.patch.object(utils, "docker_compose")

    runner = CliRunner()
    result = runner.invoke(
        plugin.command,
        commands,
        obj=Context("."),
    )

    assert result.exit_code == 0

    mocked_pathjoin.assert_called()
    mocked_docker_compose.assert_called()
