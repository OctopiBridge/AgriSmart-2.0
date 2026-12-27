"""Edge layer: simulated sensors and pumps, connected to the fog by WebSocket."""
import asyncio
import json
import random

import websockets

FOG_URL = 'ws://127.0.0.1:8765'

# sensor: (start, biggest step, minimum, maximum)
SENSORS = {'soil_moisture': (50, 4, 5, 95), 'soil_nitrogen': (140, 3, 100, 180),
           'soil_phosphorus': (38, 1, 25, 55), 'soil_potassium': (185, 3, 140, 230),
           'soil_ph': (6.4, 0.1, 5.5, 7.5), 'air_temperature': (29, 0.8, 20, 42),
           'light': (40000, 4000, 0, 100000)}
values = {(s, f): SENSORS[s][0] for s in SENSORS for f in 'ABCD'}
pumps = {f: False for f in 'ABCD'}


async def send(ws, sensor, field, value):
    await ws.send(json.dumps({'sensor': sensor, 'field': field,
                              'value': value, 'source': 'simulation'}))


async def send_readings(ws):
    while True:
        for (sensor, field), old in list(values.items()):
            _, step, low, high = SENSORS[sensor]
            change = random.uniform(-step, step)
            if sensor == 'soil_moisture':
                change = 5 if pumps[field] else -1  # watering raises moisture
            values[sensor, field] = round(max(low, min(high, old + change)), 1)
            await send(ws, sensor, field, values[sensor, field])
        for field in 'ABCD':
            await send(ws, 'motion', field, int(random.random() < 0.1))
        print('Sent readings. Pumps on:', [f for f in pumps if pumps[f]] or 'none')
        await asyncio.sleep(5)


async def receive_commands(ws):
    async for message in ws:
        command = json.loads(message)
        pumps[command['field']] = command['pump'] == 'ON'
        print('Command received:', message)


async def main():
    while True:
        try:
            async with websockets.connect(FOG_URL) as ws:
                print('Connected to fog')
                tasks = [asyncio.create_task(send_readings(ws)),
                         asyncio.create_task(receive_commands(ws))]
                done, pending = await asyncio.wait(
                    tasks, return_when=asyncio.FIRST_COMPLETED)
                for task in pending:
                    task.cancel()
                for task in done:
                    task.result()
        except (OSError, websockets.exceptions.WebSocketException) as error:
            print('Connection problem:', error)
        print('Retrying in 5 seconds')
        await asyncio.sleep(5)


if __name__ == '__main__':
    asyncio.run(main())
