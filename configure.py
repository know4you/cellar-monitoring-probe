"""Guided Cellar Monitoring Probe configuration.

Run ``python configure.py`` on the Raspberry Pi and follow the prompts.
Only Python's standard library is required.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import socket
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


DEVICE_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,80}$")


@dataclass(frozen=True)
class ProbeSettings:
    server_url: str
    device_id: str
    api_key: str
    sample_interval_seconds: int


def normalize_server_url(value: str) -> str:
    value = value.strip().rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("server address must start with http:// or https://")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("server address must be a simple base URL")
    return value


def validate_device_id(value: str) -> str:
    value = value.strip()
    if not DEVICE_ID_PATTERN.fullmatch(value):
        raise ValueError("device name may only contain letters, numbers, dot, dash, or underscore")
    return value


def validate_api_key(value: str) -> str:
    if not value or "\n" in value or "\r" in value:
        raise ValueError("API key cannot be empty or contain a line break")
    return value


def validate_interval(value: int | str) -> int:
    try:
        interval = int(value)
    except (TypeError, ValueError) as error:
        raise ValueError("reading interval must be a whole number") from error
    if not 10 <= interval <= 86_400:
        raise ValueError("reading interval must be between 10 and 86400 seconds")
    return interval


def quote_env(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_config(settings: ProbeSettings) -> str:
    return "\n".join(
        (
            f"CELLAR_SERVER_URL={quote_env(settings.server_url)}",
            f"CELLAR_DEVICE_ID={quote_env(settings.device_id)}",
            f"CELLAR_DEVICE_API_KEY={quote_env(settings.api_key)}",
            f"CELLAR_SAMPLE_INTERVAL_SECONDS={settings.sample_interval_seconds}",
            "",
        )
    )


def check_server(settings: ProbeSettings, timeout: float = 5) -> dict[str, object]:
    request = Request(
        f"{settings.server_url}/api/v1/device-check",
        headers={"X-Device-Key": settings.api_key, "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310 - user-configured server
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        if error.code == 401:
            raise ConnectionError("the server rejected the API key") from error
        raise ConnectionError(f"the server returned HTTP {error.code}") from error
    except (URLError, TimeoutError, OSError) as error:
        reason = error.reason if isinstance(error, URLError) else error
        raise ConnectionError(f"could not reach the server: {reason}") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ConnectionError("the server returned an invalid response") from error

    if payload.get("authorized") is not True:
        raise ConnectionError("the server did not confirm authorization")
    return payload


def write_config(path: Path, settings: ProbeSettings) -> None:
    path.write_text(render_config(settings), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def prompt(label: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default or ""


def collect_settings(args: argparse.Namespace) -> ProbeSettings:
    server_url = args.server_url or prompt(
        "Server address", "http://cellar-monitoring.local:8000"
    )
    device_id = args.device_id or prompt("Probe name", socket.gethostname().lower())
    api_key = args.api_key or getpass.getpass("Server API key: ")
    interval = args.interval or prompt("Seconds between readings", "60")
    return ProbeSettings(
        server_url=normalize_server_url(server_url),
        device_id=validate_device_id(device_id),
        api_key=validate_api_key(api_key),
        sample_interval_seconds=validate_interval(interval),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Connect a Cellar Monitoring Probe to its server."
    )
    parser.add_argument("--server-url", help="Server base address")
    parser.add_argument("--device-id", help="Unique name for this probe")
    parser.add_argument("--api-key", help="Server API key (prompting is safer)")
    parser.add_argument("--interval", type=int, help="Seconds between readings")
    parser.add_argument("--output", type=Path, default=Path(".env"))
    parser.add_argument(
        "--skip-test",
        action="store_true",
        help="Save without checking the server (useful before the server is online)",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    print("\nCellar Monitoring Probe setup\n")
    try:
        settings = collect_settings(args)
        if not args.skip_test:
            print("Checking the server…")
            check_server(settings)
            print("Connection and API key confirmed.")
        write_config(args.output, settings)
    except (ValueError, ConnectionError) as error:
        print(f"Setup stopped: {error}", file=sys.stderr)
        return 1

    print(f"Configuration saved to {args.output}.")
    print("The probe is ready for the sensor service.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
