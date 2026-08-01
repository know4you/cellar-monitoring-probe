# Cellar Monitoring Probe

> **Early development — hardware and software interfaces are not stable yet.**

Cellar Monitoring Probe is the Raspberry Pi device-side component of the new Cellar Monitoring (CM) system. CM succeeds the earlier Cellar-Pi project: it carries forward the useful monitoring foundation while leaving the old application and repository structure behind.

This probe reads environmental sensors, packages the measurements, and securely sends them to the separate Cellar Monitoring server.

## One system, separate components

The probe and server are separate applications with clear responsibilities:

- **This repository:** sensor access, local sampling, buffering, and delivery
- **[Cellar Monitoring server](https://github.com/know4you/cellar-monitoring):** ingestion API, storage, device status, alerts, and web dashboard

They share the **CM core contract**: device identity, configuration names, authentication, reading fields and units, API versions, and device-status meanings. Hardware support stays in the probe; storage and user-facing features stay in the server. Shared definitions can move into a dedicated CM core package once that contract is stable.

Cellar-Pi is now a legacy reference, not a dependency or the home of new CM development.

## Easy server setup

On the Raspberry Pi, run:

```bash
python configure.py
```

The guided setup asks for:

1. The Cellar Monitoring server address
2. A unique name for this probe
3. The API key configured on the server
4. The number of seconds between readings

It then checks the server address and API key and saves a private `.env` file.
No packages need to be installed for the setup tool.

The server and probe must use the same key:

```text
Server: CELLAR_DEVICE_API_KEY=your-secret-key
Probe:  CELLAR_DEVICE_API_KEY=your-secret-key
```

For unattended setup:

```bash
python configure.py \
  --server-url http://cellar-monitoring.local:8000 \
  --device-id cellar-probe-01 \
  --interval 60
```

The API key is still requested privately. Add `--skip-test` only when the server
is not running yet.

## Project status

**Current phase:** probe foundation and server connection

| Area | Status | Notes |
| --- | --- | --- |
| Probe repository | Created | Kept separate from the server |
| Guided server configuration | Working | Validates, tests, and saves probe settings |
| Server credential check | Working | Confirms URL and key without fake readings |
| Sensor reader | Planned | Hardware support will be confirmed against the actual probe |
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

## Provisional reading format

```json
{
  "device_id": "cellar-probe-01",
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

## Roadmap

- [x] Create a dedicated probe repository
- [x] Define probe and server responsibilities
- [x] Add guided, tested server configuration
- [ ] Confirm the Raspberry Pi model, sensor board, and wiring
- [ ] Build a sensor-driver interface
- [ ] Implement the first hardware reader
- [ ] Upload readings to the server ingestion API
- [ ] Add retry behavior and an on-device buffer
- [ ] Add structured logs and probe health reporting
- [ ] Package the probe as a system service
- [ ] Document installation, wiring, calibration, and upgrades
- [ ] Test recovery from power, Wi-Fi, and server outages

## Development

The configuration tests use only the Python standard library:

```bash
python -m unittest discover -s tests
```
