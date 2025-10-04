from typing import Dict

import os
from pathlib import Path

import click

from tutor import env as tutor_env  # type: ignore
from tutor import utils
from tutor.commands.context import Context  # type: ignore

from tutor_watchdog import __version__

HERE = Path(__file__).parent
templates = str(HERE / "templates")  # pylint: disable=invalid-name

PLUGIN_NAME = "watchdog"
is_production = os.getenv("OPEN_EDX_ENV", "dev") in ["prod", "production"]

config = {
    "add": {
        "SECRET_KEY": "{{ 24 | random_string }}",
        "AUTH_USERNAME": "openedx",
        "AUTH_PASSWORD": "{{ 24 | random_string }}" if is_production else "openedx",
    },
    "defaults": {
        "VERSION": __version__,
        "HOST": "watchdog.{{ LMS_HOST }}",
        "GRAFANA_DOCKER_IMAGE": "grafana/grafana:8.0.6",
        "LOKI_DOCKER_IMAGE": "grafana/loki:2.2.1",
        "PROMETHEUS_DOCKER_IMAGE": "prom/prometheus:v2.28.1",
        "CADVISOR_DOCKER_IMAGE": "gcr.io/cadvisor/cadvisor:v0.40.0",
    },
}

hooks = {"": [""]}


def patches() -> Dict[str, str]:
    all_patches = {}
    for path in (HERE / "patches").glob("*"):
        all_patches[path.name] = path.read_text(encoding="utf-8")
    return all_patches


@click.group(help="Watchdog")
def command() -> None:
    """Make a group command for the plugin."""
    return None


@click.command(name="init", help="Init plugin")
@click.pass_obj
def init(context: Context) -> None:
    source = Path(
        tutor_env.pathjoin(
            context.root,
            "plugins",
            PLUGIN_NAME,
            "apps",
            "docker-compose.override.yml",
        ),
    )

    target = Path(
        tutor_env.pathjoin(
            context.root,
            "local",
            "docker-compose.override.yml",
        ),
    )

    target.write_text(source.read_text(encoding="utf8"), encoding="utf8")


@click.command(name="start", help="Run all monitor services")
@click.option("-d", "--detach", is_flag=True, help="Start in daemon mode")
@click.pass_obj
def start(context: Context, detach: bool) -> None:
    args = ["up", "--remove-orphans"]
    if detach:
        args.append("--detach")

    path = tutor_env.pathjoin(
        context.root,
        "plugins",
        PLUGIN_NAME,
        "apps",
        "docker-compose.yml",
    )

    utils.docker_compose(
        "-f",
        path,
        "--project-name",
        PLUGIN_NAME,
        *args,
    )


@click.command(name="stop", help="Stop all monitor services")
@click.pass_obj
def stop(context: Context) -> None:
    path = tutor_env.pathjoin(
        context.root,
        "plugins",
        PLUGIN_NAME,
        "apps",
        "docker-compose.yml",
    )

    utils.docker_compose(
        "-f",
        path,
        "--project-name",
        PLUGIN_NAME,
        "stop",
    )


@click.command(name="reboot", help="Reboot all monitor services")
@click.option("-d", "--detach", is_flag=True, help="Start in daemon mode")
@click.pass_context
def reboot(context: click.Context, detach: bool) -> None:
    context.invoke(stop)
    context.invoke(start, detach=detach)


@click.command(help="View output from monitor containers.")
@click.option("-f", "--follow", is_flag=True, help="Follow log output")
@click.option("--tail", type=int, help="Number of lines to show from each container")
@click.argument("service", nargs=-1)
@click.pass_obj
def logs(context: Context, follow: bool, tail: bool, service: str) -> None:
    args = ["logs"]
    if follow:
        args.append("--follow")
    if tail is not None:
        args += ["--tail", str(tail)]
    args += service

    path = tutor_env.pathjoin(
        context.root,
        "plugins",
        PLUGIN_NAME,
        "apps",
        "docker-compose.yml",
    )

    utils.docker_compose(
        "-f",
        path,
        "--project-name",
        PLUGIN_NAME,
        *args,
    )


command.add_command(init)
command.add_command(start)
command.add_command(stop)
command.add_command(reboot)
command.add_command(logs)
