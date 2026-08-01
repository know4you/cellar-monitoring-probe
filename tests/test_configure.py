from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configure import (
    ProbeSettings,
    normalize_server_url,
    render_config,
    validate_device_id,
    validate_interval,
    write_config,
)


class ConfigurationTests(TestCase):
    def test_normalizes_server_url(self) -> None:
        self.assertEqual(
            normalize_server_url(" https://monitor.example.com/ "),
            "https://monitor.example.com",
        )

    def test_rejects_invalid_values(self) -> None:
        with self.assertRaises(ValueError):
            normalize_server_url("monitor.example.com")
        with self.assertRaises(ValueError):
            validate_device_id("cellar probe 1")
        with self.assertRaises(ValueError):
            validate_interval(5)

    def test_renders_and_writes_config(self) -> None:
        settings = ProbeSettings(
            server_url="https://monitor.example.com",
            device_id="cellar-probe-01",
            api_key='secret"value',
            sample_interval_seconds=60,
        )
        rendered = render_config(settings)
        self.assertIn('CELLAR_DEVICE_ID="cellar-probe-01"', rendered)
        self.assertIn('CELLAR_DEVICE_API_KEY="secret\\"value"', rendered)

        with TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            write_config(path, settings)
            self.assertEqual(path.read_text(encoding="utf-8"), rendered)

