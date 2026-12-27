async function live() {
    const API = window.AGRISMART_CONFIG?.API_BASE_URL || 'http://localhost:5001';
    const get = async path => (await fetch(API + path)).json();
    const [a, e] = await Promise.all([get('/api/analytics'), get('/api/events')]);
    const values = document.querySelectorAll('.dash-kpi-value');
    const subs = document.querySelectorAll('.dash-kpi-sub');
    values[1].textContent = a.devices.Active || 0;
    subs[1].textContent = `${a.devices.Offline || 0} offline`;
    values[2].textContent = e.total;
    subs[2].textContent = 'Active events';
    values[3].textContent = a.average === null ? '–' : `${a.average}%`;
    document.querySelector('#events ul').replaceChildren(...e.events.slice(0, 3).map(x => {
        const li = document.createElement('li');
        li.textContent = `${x.severity}: ${x.message}`;
        return li;
    }));
    document.getElementById('simulator')?.remove();
}
live();
setInterval(live, 10000);
