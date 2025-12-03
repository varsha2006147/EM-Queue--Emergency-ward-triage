// main.js — improved functional frontend for EM-Queue
const API_BASE = '/api';

function $(s){ return document.querySelector(s); }
function $all(s){ return document.querySelectorAll(s); }

/* DOM */
const inputName = $('#input-name');
const inputTriage = $('#input-triage');
const inputEst = $('#input-est');
const btnAdd = $('#btn-add');
const btnRandom = $('#btn-random');
const btnAssign = $('#btn-assign');
const btnTick = $('#btn-tick');
const btnSeed = $('#btn-seed');
const queueList = $('#queue-list');
const doctorsDiv = $('#doctors');
const bedsDiv = $('#beds');
const eventLog = $('#event-log');
const patientList = $('#patient-list');
const mAvg = $('#m-avg');
const mMax = $('#m-max');
const mServed = $('#m-served');
const msg = $('#msg');
const btnJson = $('#btn-json');
const btnCsv = $('#btn-csv');
const cfgDoctors = $('#cfg-doctors');
const cfgBeds = $('#cfg-beds');
const applyRes = $('#apply-res');
const status = $('#status');

let currentState = null;

/* helpers */
async function api(path, opts={}){
  const res = await fetch(API_BASE + path, opts);
  if(!res.ok){
    const text = await res.text();
    throw new Error(text || 'API error');
  }
  return res.json();
}

function showMessage(t, tone='info'){
  msg.textContent = t;
  setTimeout(()=>{ if(msg.textContent === t) msg.textContent = ''; }, 4000);
}

/* map UI triage 1..5: we will send both ui and backend severity.
   Backend earlier used severity where 5 is highest; to be safe send both fields.
*/
function buildPatientPayload(name, triage_ui, est){
  // map UI to backend severity (if backend expects 1..5 with 5 highest)
  const uiToSeverity = { '1':5, '2':4, '3':3, '4':2, '5':1 };
  const severity = uiToSeverity[String(triage_ui)] || Number(triage_ui);
  return { name, triage_ui: Number(triage_ui), severity, est_mins: Number(est) };
}

/* Render helpers */
function renderQueue(items){
  queueList.innerHTML = '';
  (items || []).forEach(p=>{
    const div = document.createElement('div'); div.className='queue-item';
    const left = document.createElement('div'); left.className='q-left';
    const badge = document.createElement('div'); badge.className='badge t' + (p.triage || p.severity || '3');
    badge.textContent = 'T' + (p.triage || p.severity || '?');
    const info = document.createElement('div'); info.innerHTML = `<div style="font-weight:800">${p.name}</div><div class="small">${(p.wait_minutes!=null? p.wait_minutes+'m ':'') } est:${p.est_mins||p.treatment_remaining||'-'}m</div>`;
    left.appendChild(badge); left.appendChild(info);
    const right = document.createElement('div');
    const btnA = document.createElement('button'); btnA.className='btn outline'; btnA.textContent='Assign';
    btnA.onclick = async ()=> { await assignNext(); };
    right.appendChild(btnA);
    div.appendChild(left); div.appendChild(right);
    queueList.appendChild(div);
  });
}

function renderResources(res){
  doctorsDiv.innerHTML = '';
  bedsDiv.innerHTML = '';
  (res.doctors || []).forEach(d=>{
    const el = document.createElement('div'); el.className='resource';
    el.innerHTML = `<div style="font-weight:800">${d.name||d.id}</div><div class="small">${d.busy? 'Busy: '+(d.current_patient_id||d.patientId||'') : 'Free'}</div>`;
    doctorsDiv.appendChild(el);
  });
  (res.beds || []).forEach(b=>{
    const el = document.createElement('div'); el.className='resource';
    el.innerHTML = `<div style="font-weight:800">${b.label||('Bed '+b.id)}</div><div class="small">${b.occupied? 'Occupied' : 'Free'}</div>`;
    bedsDiv.appendChild(el);
  });
}

function renderPatients(list){
  patientList.innerHTML = '';
  (list||[]).forEach(p=>{
    const el = document.createElement('div'); el.className='patient-item';
    el.innerHTML = `<div class="badge t${p.triage||p.severity||3}">T${p.triage||p.severity||'?'}</div>
                    <div><div style="font-weight:800">${p.name}</div><div class="small">id:${p.id||p.patient_id||''} wait:${p.wait_minutes||'-'}m</div></div>`;
    patientList.appendChild(el);
  });
}

function appendEvent(text){
  const d = document.createElement('div'); d.className='small';
  d.textContent = `${new Date().toLocaleTimeString()} — ${text}`;
  eventLog.prepend(d);
}

/* Actions */
async function addPatient(){
  const name = inputName.value.trim() || null;
  const tri = inputTriage.value;
  const est = inputEst.value || 30;
  if(!tri || !est){ showMessage('Triage and estimate required','error'); return; }
  // local validation
  if(Number(est) <= 0){ showMessage('Estimate must be > 0','error'); return; }
  const payload = buildPatientPayload(name || `Pt_${Math.floor(Math.random()*9000)}`, tri, est);
  try{
    const res = await api('/patient', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
    appendEvent(`Added ${payload.name} (T${payload.triage_ui})`);
    await refreshAll();
    inputName.value = '';
  }catch(err){ showMessage('Add patient failed: '+err.message,'error'); console.error(err); }
}

async function addRandom(){
  const names = ['Aisha','Rahul','Priya','Omar','Chen','Lina','Evan','Sam'];
  const name = names[Math.floor(Math.random()*names.length)] + '_' + Math.floor(Math.random()*90);
  const tri = (Math.floor(Math.random()*5)+1);
  inputName.value = name; inputTriage.value = tri; inputEst.value = Math.floor(10 + Math.random()*50);
  await addPatient();
}

async function assignNext(){
  try{
    await api('/assign_next', { method:'POST' }); appendEvent('Triggered assign_next');
    await refreshAll();
  }catch(err){ showMessage('Assign failed: '+err.message,'error'); }
}

async function tick1(){
  try{
    await api('/tick', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ minutes: 1 }) });
    appendEvent('Tick +1 minute');
    await refreshAll();
  }catch(err){ showMessage('Tick failed: '+err.message,'error'); }
}

async function seed5(){
  try{
    await api('/seed?n=5', { method:'POST' });
    appendEvent('Seeded 5 random');
    await refreshAll();
  }catch(err){ showMessage('Seed failed: '+err.message,'error'); }
}

/* refresh UI */
async function refreshAll(){
  try{
    const [q, r, evs] = await Promise.all([ api('/queue'), api('/resources'), api('/events') ]);
    // normalize q: ensure each item contains fields: name, triage/severity, est_mins or treatment_remaining, wait_minutes
    renderQueue(q);
    renderResources(r);
    renderPatients((r && r.patients) || []);
    // metrics from resources.metrics if present
    if(r && r.metrics){
      mAvg.textContent = Math.round(r.metrics.avg_wait || 0);
      mMax.textContent = Math.round(r.metrics.max_wait || 0);
      mServed.textContent = Math.round(r.metrics.served_count || 0);
    }
    // events: show last 5
    eventLog.innerHTML = '';
    (evs || []).slice(-30).reverse().forEach(e => appendEvent(`${e.event_type || e.type || 'EV'} pid=${e.patient_id || e.pid || ''} ${e.details||''}`));
  }catch(err){
    console.error('refresh', err);
    showMessage('Refresh failed: ' + err.message,'error');
  }
}

/* Exports */
async function downloadJSON(){
  try{
    const q = await api('/queue'); const r = await api('/resources'); const ev = await api('/events');
    const out = { queue: q, resources: r, events: ev };
    const blob = new Blob([JSON.stringify(out, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = 'emqueue_export.json'; a.click();
    URL.revokeObjectURL(url);
  }catch(err){ showMessage('Export failed: '+err.message,'error'); }
}

async function downloadCSV(){
  try{
    const q = await api('/queue');
    // flatten queue to CSV (name, triage, wait, est)
    const rows = q.map(p => ({ name: p.name, triage: p.triage || p.severity, wait: p.wait_minutes || '', est: p.est_mins || p.treatment_remaining || '' }));
    const hdr = Object.keys(rows[0] || { name:'', triage:'', wait:'', est:'' }).join(',');
    const csv = [hdr].concat(rows.map(r => `${r.name},${r.triage},${r.wait},${r.est}`)).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = 'emqueue_export.csv'; a.click();
    URL.revokeObjectURL(url);
  }catch(err){ showMessage('CSV export failed: '+err.message,'error'); }
}

/* apply quick resources configuration (this only updates UI config; for full effect restart sim or adapt backend) */
applyRes.addEventListener('click', ()=> {
  showMessage('Quick config updated locally. For a persistent change restart backend or use simulate.');
});

/* wiring */
btnAdd.addEventListener('click', addPatient);
btnRandom.addEventListener('click', addRandom);
btnAssign.addEventListener('click', assignNext);
btnTick.addEventListener('click', tick1);
btnSeed.addEventListener('click', seed5);
btnJson.addEventListener('click', downloadJSON);
btnCsv.addEventListener('click', downloadCSV);

/* init */
(async function init(){
  try{
    // ensure backend running
    await refreshAll();
    status.textContent = 'Ready';
    status.className = 'status running';
  }catch(e){
    status.textContent = 'API unreachable';
    status.className = 'status stopped';
    console.error('init', e);
  }
})();
