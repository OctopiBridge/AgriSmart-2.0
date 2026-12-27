# AgriSmart-2.0
with edge fog cloud implementation

# AgriSmart 2.0

Smart Agriculture and Precision Farming Management System, built for EEI5376 Embedded Systems and IoT. Sensors and pumps are **simulated**.

## Architecture

```
edge/edge_simulator.py  <-- WebSocket (8765) -->  fog/fog_server.py  -- REST -->  cloud/app.py (5001)
                                                  fog HTTP (5000)   <-- REST --  cloud/app.py
```

| Layer | Program | Job |
|---|---|---|
| Edge | `edge/edge_simulator.py` | Sends simulated readings every 5 seconds and obeys pump commands |
| Fog | `fog/fog_server.py` | Forwards changed readings to the cloud and sends pump commands |
| Cloud | `cloud/app.py` | Web pages, API, database, alerts and analytics |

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
pip install -r requirements.txt websockets requests
```

Windows (Command Prompt):

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt websockets requests
```

## Run

Open three terminals in the project folder, activate the virtual environment in each, and start one program in each, in this order:

```bash
python cloud/app.py
python fog/fog_server.py
python edge/edge_simulator.py
```

Open http://localhost:5001/login.html. The database is created automatically with sample fields and devices. Press `Ctrl+C` to stop a program.

If the login page does not let you register, create a test account (Linux or macOS) while `app.py` is running:

```bash
curl -X POST http://localhost:5001/api/register -H "Content-Type: application/json" -d '{"username":"demo","password":"demo1234","email":"demo@example.com"}'
```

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
| Settings | `settings.html` |

## Pump control

The Start and Stop buttons on the Operations page send commands through the fog to the simulator. You can also control the fog directly (Linux or macOS):

```bash
curl -X PUT http://localhost:5000/control -H "Content-Type: application/json" -d '{"field":"A","command":"AUTO"}'
```

`command` is `ON`, `OFF` or `AUTO`. In `AUTO`, the pump starts below 30% soil moisture and stops above 60%. Fields `A` to `D` are the first four registered fields.

## Sample history (optional)

To add 7 days of simulated hourly data, if `cloud/seed_history.py` is present:

```bash
cd cloud
python seed_history.py
```

This replaces each device's current history and latest readings.

## Demo checklist

1. Start the three programs and log in.
2. Press **Start** on a field and show `Command received` in the simulator terminal.
3. Press **Stop**.
4. Show a new alert on the Event Processing page and acknowledge it.
5. Show the Analytics page and export the CSV.

## Troubleshooting

- **Cannot connect:** check that all three programs are still running.
- **`ModuleNotFoundError`:** activate the virtual environment and run the install command again.
- **Pump stops by itself:** the cloud stops irrigation above the high moisture threshold (90% by default). Refresh the Operations page.

## Known limitations

- The Operations page has no Auto/Manual switch yet, and does not show changes made directly on the fog.
- The browser Sensor Simulator sends to the cloud directly, not over WebSocket. Use `edge_simulator.py` to demonstrate WebSocket.
- The API has no server-side login check, so run it only on a trusted computer or network.
- This uses development servers and is not ready for production.

## Licence

See `LICENSE`.
