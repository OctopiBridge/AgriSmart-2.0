"""Run once from the AgriSmart-websocket folder: moves the water tank to the edge."""
import re, shutil
from pathlib import Path

LOOP = """        tank['level'] -= sum(pumps.values())
        if tank['level'] <= 25:
            tank['filling'] = True
        if tank['filling']:
            tank['level'] += 8
        if tank['level'] >= 90:
            tank['filling'] = False
        tank['level'] = max(0, min(100, tank['level']))
        await ws.send(json.dumps({'tank': tank['level']}))
        print('Tank:', tank['level'], '%', '(filling)' if tank['filling'] else '')
        print('Devices sending:'"""

FOG = """            if message.startswith('{"tank"'):
                url = CLOUD_URL.rsplit('/', 1)[0] + '/operations/tank-level'
                try:
                    await asyncio.to_thread(requests.post, url, json=json.loads(message), timeout=5)
                except requests.RequestException as error:
                    print('Cloud error:', error)
                continue
            try:
                reading = json.loads(message)"""

CLOUD = '''

# ---- The tank is measured at the edge; the cloud only records it ----
@operations_bp.route('/api/operations/tank-level', methods=['POST'])
def tank_level():
    level = int((request.get_json(silent=True) or {}).get('tank', 0))
    with closing(get_db_connection()) as conn, conn:
        fields = json.loads(_get_state_row(conn)['fields_json'])
        if level < CUTOFF:
            for field in fields:
                if field.get('startedAt'):
                    _stop_field_pump(conn, field, int(time.time() * 1000))
        conn.execute('UPDATE operations_state SET tank = ?, fields_json = ? WHERE id = 1',
                     (level, json.dumps(fields)))
    return jsonify({'success': True})


@operations_bp.after_app_request
def sync_tank_button(response):
    """Tell the edge when the Simulate low tank / Refill button is pressed."""
    if request.method == 'POST' and request.path == '/api/operations/tank' and response.status_code < 400:
        with closing(get_db_connection()) as conn:
            low = conn.execute('SELECT tank FROM operations_state WHERE id = 1').fetchone()['tank'] < CUTOFF
        req = urllib.request.Request('http://127.0.0.1:5000/actuator', json.dumps({'name': 'tank', 'on': low}).encode(),
                                     {'Content-Type': 'application/json'}, method='PUT')
        try:
            urllib.request.urlopen(req, timeout=3).close()
        except OSError as error:
            print('Fog not reached:', error)
    return response
'''

edge, fog, ops = (Path(p) for p in ('edge/edge_simulator.py', 'fog/fog_server.py', 'cloud/operations.py'))
e, f, o = edge.read_text(), fog.read_text(), ops.read_text()
if 'tank-level' in o:
    raise SystemExit('Already updated.')
edits_ok = ('devices, values, pumps = [], {}, {}' in e and "        print('Devices sending:'" in e
            and "        elif 'actuator' in data:" in e
            and '            try:\n                reading = json.loads(message)' in f and 'sync_security' in o)
if not edits_ok:
    raise SystemExit('Nothing changed. Run actuators_update.py first, or send me the three files.')
e = e.replace('devices, values, pumps = [], {}, {}', "devices, values, pumps = [], {}, {}\ntank = {'level': 72, 'filling': False}", 1)
e = e.replace("        print('Devices sending:'", LOOP, 1)
e = e.replace("        elif 'actuator' in data:", "        elif data.get('actuator') == 'tank':\n"
              "            tank['level'] = 12 if data['on'] else 72\n        elif 'actuator' in data:", 1)
f = f.replace('            try:\n                reading = json.loads(message)', FOG, 1)
o = re.sub(r"\n\n# ---- Simulated water tank.*?\(tank,\)\)\n", '', o, flags=re.S)  # remove cloud simulation
for path, text in ((edge, e), (fog, f), (ops, o + CLOUD)):
    shutil.copy(path, str(path) + '.bak7')
    path.write_text(text)
print('Done. Restart all three programs.')
