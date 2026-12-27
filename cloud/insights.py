"""Analytics, dashboard and event data, calculated in Python."""
import csv, io
from contextlib import closing
from flask import Blueprint, Response, jsonify, request
from db import get_db_connection

insights_bp = Blueprint('insights', __name__)


def field_names(conn):
    """Simulator letters A-D are the first four registered fields."""
    rows = conn.execute('SELECT name FROM fields ORDER BY id LIMIT 4').fetchall()
    return dict(zip('ABCD', (r['name'] for r in rows)))


def summarise(hours, only=''):
    since, size = f'-{hours} hours', hours * 150  # about 24 points
    with closing(get_db_connection()) as conn:
        names = field_names(conn)
        series, latest, temps = {}, {}, []
        for r in conn.execute(
                "SELECT field_name f, sensor_type s, AVG(value) a, MAX(value) m, "
                "CAST(strftime('%s', created_at) AS INTEGER) / ? t FROM sensor_readings "
                "WHERE created_at >= datetime('now', ?) AND sensor_type IN "
                "('soil_moisture', 'air_temperature') GROUP BY f, s, t ORDER BY t",
                (size, since)):
            name = names.get(r['f'], r['f'])
            if only and name != only:
                continue
            if r['s'] == 'soil_moisture':
                series.setdefault(name, []).append(round(r['a'], 1))
                latest[name] = round(r['a'], 1)
            else:
                temps.append(r['m'])

        def counts(sql, *args):
            return {r[0]: r[1] for r in conn.execute(sql, args)}

        return {
            'fields': list(names.values()),
            'moisture': series,
            'latest': latest,
            'average': round(sum(latest.values()) / len(latest), 1) if latest else None,
            'peakTemp': max(temps) if temps else None,
            'events': counts("SELECT category, COUNT(*) FROM alerts WHERE created_at >= "
                             "datetime('now', ?) GROUP BY category", since),
            'devices': counts('SELECT status, COUNT(*) FROM devices GROUP BY status'),
            'irrigation': counts(
                "SELECT date(created_at), SUM(CAST(duration AS INTEGER)) FROM operations_history "
                "WHERE duration LIKE '% min' AND created_at >= datetime('now', ?) "
                "GROUP BY 1", since),
        }


def recent_events(status='active', limit=50):
    with closing(get_db_connection()) as conn:
        names = field_names(conn)
        rows = [dict(r) for r in conn.execute(
            'SELECT * FROM alerts WHERE status = ? ORDER BY id DESC LIMIT ?', (status, limit))]
        total = conn.execute('SELECT COUNT(*) FROM alerts WHERE status = ?', (status,)).fetchone()[0]
    for row in rows:
        letter = row['field_name']
        if letter in names:
            row['field_name'] = names[letter]
            row['message'] = row['message'].replace(f'Field {letter} ', f'{names[letter]}: ')
    return {'total': total, 'events': rows}


def hours_arg():
    return min(max(request.args.get('hours', 24, type=int), 1), 168)


@insights_bp.route('/api/analytics')
def analytics():
    return jsonify(summarise(hours_arg(), request.args.get('field', '')))


@insights_bp.route('/api/analytics/export')
def export():
    data = summarise(hours_arg(), request.args.get('field', ''))
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(['field', 'latest_moisture_percent'])
    writer.writerows(data['latest'].items())
    return Response(out.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=analytics.csv'})


@insights_bp.route('/api/events')
def events():
    return jsonify(recent_events(request.args.get('status', 'active')))
