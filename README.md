# Cellar Monitoring Probe

> **Early development — hardware and software interfaces are not stable yet.**

Cellar Monitoring Probe is the Raspberry Pi device-side component of the Cellar Monitoring project. It reads environmental sensors in a cellar, packages the measurements, and securely sends them to the separate Cellar Monitoring server.

This repository is intentionally independent from the server repository:

- **This repository:** sensor access, local sampling, buffering, and delivery
- **[Cellar Monitoring server](https://github.com/know4you/cellar-monitoring):** ingestion API, storage, device status, alerts, and web dashboard

## Project status

**Current phase:** planning and initial probe foundation

| Area | Status | Notes |
| --- | --- | --- |
| Probe repository | Created | Kept separate from the server |
| Server payload contract | Drafted | Initial JSON contract is available in the server project |
| Sensor reader | Planned | Hardware support will be confirmed against the actual probe |
| Local configuration | Planned | Device ID, server URL, credentials, and sample interval |
| Offline buffering | Planned | Preserve readings during network outages |
| Secure upload | Planned | HTTPS and a revocable per-device credential |
| Service installation | Planned | Run automatically on Raspberry Pi startup |
| Hardware documentation | Planned | Wiring, supported boards, and enclosure guidance |

## Planned data flow

```text
Environmental sensor
  └─ Raspberry Pi probe
       ├─ Read and validate measurements
       ├─ Add device identity and timestamp
       ├─ Buffer locally if the network is unavailable
       └─ Send via HTTPS
            └─ Cellar Monitoring server
                 ├─ Store history
                 ├─ Determine device status
                 ├─ Display the web dashboard
                 └─ Send alerts (planned)
```

## Probe responsibilities

The probe should stay small and dependable. Its responsibilities are:

1. Read temperature and humidity, with optional pressure, battery, and signal information.
2. Attach a stable device ID and UTC timestamp.
3. Validate measurements before transmission.
4. Upload readings at a configurable interval.
5. Retry safely and buffer readings during server or network outages.
6. Report enough health information for the server to identify an offline or unhealthy probe.

Dashboard code, long-term history, user accounts, and alert delivery belong in the server repository.

## Provisional reading format

The first server contract expects data shaped like this:

```json
{
  "device_id": "cellar-pi-01",
  "recorded_at": "2026-07-31T20:30:00Z",
  "temperature_c": 12.4,
  "humidity_percent": 68.2,
  "pressure_hpa": 1012.7,
  "battery_percent": 91,
  "signal_dbm": -58,
  "sensor": "bme280",
  "firmware_version": "0.1.0"
}
```

The exact sensor model and fields will be finalized after testing with the physical probe. The probe must not place credentials in source code or commit them to Git.

## Planned configuration

Configuration will be provided outside the source code and will include values similar to:

```text
CELLAR_DEVICE_ID=cellar-pi-01
CELLAR_SERVER_URL=https://monitor.example.com
CELLAR_DEVICE_API_KEY=<secret>
CELLAR_SAMPLE_INTERVAL_SECONDS=60
```

## Roadmap

- [x] Create a dedicated probe repository
- [x] Define the separation between probe and server responsibilities
- [ ] Confirm the Raspberry Pi model, sensor board, and wiring
- [ ] Build a sensor-driver interface
- [ ] Implement the first hardware reader
- [ ] Add configuration validation
- [ ] Upload readings to the server ingestion API
- [ ] Add retry behavior and an on-device buffer
- [ ] Add structured logs and probe health reporting
- [ ] Package the probe as a system service
- [ ] Document installation, wiring, calibration, and upgrades
- [ ] Test recovery from power, Wi-Fi, and server outages

## Development principles

- Fail safely when a sensor returns an invalid value.
- Never lose measurements merely because the server is temporarily unavailable.
- Keep credentials out of logs and source control.
- Use UTC timestamps and explicit measurement units.
- Keep probe code independent from the server implementation.
- Prefer simple components that are easy to recover on an unattended Raspberry Pi.

## Related project

The separate server and dashboard live at [know4you/cellar-monitoring](https://github.com/know4you/cellar-monitoring).
