# AgriSmart 2.0

Smart Agriculture and Precision Farming Management System, built for EEI5376 Embedded Systems and IoT. Sensors, pumps and other actuators are **simulated**.

## Architecture

```
 EDGE                          FOG                                CLOUD
 edge/edge_simulator.py <-WS 8765-> fog/fog_server.py <-REST-> cloud/app.py (5001)
                                    fog/rules.py
 Browser (simulator page) <-WS 8766-> fog        Browser (portal pages) <-REST-> cloud
```

| Layer | Program | Job |
|---|---|---|
| Edge | `edge/edge_simulator.py` | Sends readings and tank level every 5 seconds; obeys pump and actuator commands |
| Fog | `fog/fog_server.py`, `fog/rules.py` | Forwards changed readings, applies thresholds, controls pumps and security |
| Cloud | `cloud/app.py` | Web pages, API, SQLite database, alerts and analytics |

| Port | Used for |
|---|---|
| 5001 | Cloud web pages and REST API |
| 5000 | Fog HTTP (`/control`, `/actuator`) |
| 8765 | WebSocket: edge to fog |
| 8766 | WebSocket: browser manual readings to fog |

## Requirements

Python 3.10 or newer, pip and Git.

## Setup (once)

```bash
git clone https://github.com/OctopiBridge/AgriSmart-2.0.git
cd AgriSmart-2.0
```

Linux or macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows (Command Prompt):

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run

Open three terminals in the project folder, activate the virtual environment in each, and start one program in each, in this order:

```bash
python cloud/app.py
python fog/fog_server.py
python edge/edge_simulator.py
```

Open http://localhost:5001/login.html and register an account. The database is created automatically with sample fields and devices. Press `Ctrl+C` to stop a program.

## Modes

All three start in **Manual**.

| Setting | Where | Automatic behaviour |
|---|---|---|
| Input source: *Edge simulator* | Sensor Simulator page | The cloud accepts edge readings. In Manual they are ignored. |
| Irrigation: *Auto* | Operations page | The fog starts and stops pumps from soil moisture |
| Security: *Auto (on motion)* | Operations page | Motion turns on the floodlight and alarm for 20 seconds |

In irrigation Auto, a pump starts when moisture is at or below the low threshold (30% by default) and stops 30 points higher, capped at the high threshold. Field and sensor overrides apply.

## Pages

| Page | Address (after `http://localhost:5001/`) |
|---|---|
| Dashboard | `dashboard.html` |
| Field management | `field-management.html` |
| Device management | `device-management.html` |
| Event processing | `events.html` |
| Analytics and CSV export | `analytics.html` |
| Operations | `operations.html` |
| Sensor simulator and thresholds | `simulator.html` |
| User guide | `settings.html` |

## Direct fog control (Linux or macOS)

```bash
curl -X PUT http://localhost:5000/control -H "Content-Type: application/json" -d '{"field":"A","command":"ON"}'
```

`command` is `ON`, `OFF`, `AUTO` or `MANUAL`. Fields are lettered `A` to `J` in the order they were registered.

## Sample history (optional)

```bash
cd cloud
python seed_history.py
```

Adds 7 days of simulated hourly data and replaces each device's current history and latest readings.

## Demo checklist

1. Start the three programs and log in.
2. On the Sensor Simulator page, set **Input source** to *Edge simulator*.
3. On the Operations page, press **Start** on a field and show `Command received` in the edge terminal. Press **Stop**.
4. Set **Irrigation** to *Auto* and watch a pump start when moisture falls.
5. Set **Input source** back to *Manual*, send *Dry soil 15%*, and acknowledge the alert on the Event Processing page.
6. Show the Analytics page and export the CSV.

## Troubleshooting

- **Cannot connect:** check that all three programs are still running.
- **Edge readings do not appear:** set **Input source** to *Edge simulator*.
- **`ModuleNotFoundError`:** activate the virtual environment and run the install command again.
- **Pump will not start:** the tank is below 20%.

## Known limitations

- Portal pages and fog-to-cloud traffic use REST. WebSocket is used between edge and fog, and for browser manual readings.
- The fog and edge connect over `127.0.0.1`, so they run on one computer.
- After a manual stop, irrigation Auto may not restart that pump straight away.
- Only fields `A` to `J` can be controlled.
- The API has no server-side login check and runs in debug mode, so use it only on a trusted computer.
- Some tests in `cloud/tests` currently fail.
- The in-app user guide is out of date for Analytics and Operations.

## Licence

See `LICENSE`.
