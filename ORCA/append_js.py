"""
Appends updated frontend script with API Key manager and high-performance server communication.
"""

js_code = r'''
<script>
/* ORCA AI — Marine Intelligence Network Frontend */
'use strict';

const API_BASE = window.location.protocol.startsWith('http') ? window.location.origin : 'http://127.0.0.1:5000';

const AG = {
  weather:       {name:'Weather Agent',      emoji:'🌤️',col:'var(--blue)',  desc:'Real-time storm tracking, cyclone monitoring, wave & wind forecasting, monsoon analysis, atmospheric pressure systems.'},
  geofencing:    {name:'Geofencing Agent',   emoji:'🗺️',col:'var(--c)',     desc:'Marine Protected Area boundaries, AIS vessel tracking, exclusion zone enforcement, 14 active MPA zones monitored.'},
  risk_safety:   {name:'Risk & Safety Agent',emoji:'⚠️',col:'var(--red)',   desc:'Environmental risk scoring, pollution monitoring, 12 ocean buoy network, vessel collision risk, hazard detection.'},
  route_planner: {name:'Route Planner Agent',emoji:'🧭',col:'var(--amb)',   desc:'Fuel-optimal route computation, waypoint planning, ETA calculation, weather avoidance routing, traffic density analysis.'},
  sea_temp:      {name:'Sea Temp Agent',     emoji:'🌡️',col:'var(--blue)',  desc:'SST prediction using satellite data, thermal anomaly detection, warm-core eddies, coral bleaching Degree Heating Weeks.'},
  biodiversity:  {name:'Biodiversity Agent', emoji:'🐋',col:'var(--grn)',   desc:'847 species tracked across 6 reef systems, cetacean migration routes, coral health index, ecosystem biodiversity scoring.'},
  orchestrator:  {name:'Orchestrator Agent', emoji:'🧠',col:'var(--purp)',  desc:'Routes every query to all 6 specialist agents simultaneously, collects responses, synthesizes unified intelligence reports.'},
};

let socket = null;
let chatMode = 'research';
let agProg = {};
let actLog = [];
let chartsOK = false;
let mapAF = null;
let mapTick = 0;

Object.keys(AG).forEach(k => agProg[k] = 88 + Math.floor(Math.random() * 10));

document.addEventListener('DOMContentLoaded', () => {
  spawnParticles();
  startClock();
  bindAllNav();
  buildAgentNet();
  buildAgentsPage();
  buildCrList();
  buildChatSugs();
  buildZoneList();
  document.getElementById('wtime').textContent = nowTime();
  refreshAllProg();
  connectServer();
  setTimeout(initMiniChart, 400);
});

function spawnParticles() {
  const bg = document.getElementById('particles');
  if(!bg) return;
  for (let i = 0; i < 30; i++) {
    const p = document.createElement('div');
    p.className = 'pt';
    const s = 2 + Math.random() * 4;
    const cols = ['var(--c)','var(--blue)','var(--purp)','var(--grn)'];
    const col = cols[Math.floor(Math.random() * cols.length)];
    p.style.cssText = `left:${Math.random()*100}%;width:${s}px;height:${s}px;background:${col};animation-delay:${Math.random()*15}s;animation-duration:${12+Math.random()*16}s`;
    bg.appendChild(p);
  }
}

function startClock() {
  const tick = () => {
    document.getElementById('clk').textContent = new Date().toLocaleString('en-IN', {
      timeZone:'Asia/Kolkata',hour12:false,day:'2-digit',month:'short',
      hour:'2-digit',minute:'2-digit',second:'2-digit'
    }) + ' IST';
  };
  tick(); setInterval(tick, 1000);
}

function bindAllNav() {
  document.addEventListener('click', e => {
    const tabEl = e.target.closest('[data-tab]');
    if (tabEl) goTab(tabEl.dataset.tab);

    const qEl = e.target.closest('[data-query]');
    if (qEl) quickAsk(qEl.dataset.query);
  });

  document.getElementById('rfBtn').addEventListener('click', () => {
    connectServer(); toast('Syncing with ORCA server...', 'info');
  });

  document.getElementById('clrActBtn').addEventListener('click', () => {
    actLog = [];
    ['dashFeed','liveFeed'].forEach(id => { const el = $id(id); if (el) el.innerHTML = ''; });
  });

  document.getElementById('btnR').addEventListener('click', () => setMode('research'));
  document.getElementById('btnF').addEventListener('click', () => setMode('fisher'));
  document.getElementById('clearBtn').addEventListener('click', clearChat);
  document.getElementById('sendbtn').addEventListener('click', sendMsg);
  
  document.getElementById('minput').addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMsg(); }
  });
  document.getElementById('minput').addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
  });

  document.getElementById('keyModalBtn').addEventListener('click', openKeyModal);
}

function openKeyModal() { $id('keyModal').classList.add('show'); $id('apiKeyInput').focus(); }
function closeKeyModal() { $id('keyModal').classList.remove('show'); }

function saveApiKey() {
  const key = $id('apiKeyInput').value.trim();
  if(!key) { toast('Please enter an API key', 'warn'); return; }
  
  fetch(`${API_BASE}/api/config/key`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({api_key: key})
  })
  .then(r => r.json())
  .then(data => {
    if(data.success) {
      toast('✅ Gemini API connected & saved!', 'success');
      closeKeyModal();
      connectServer();
    } else {
      toast('❌ Error: ' + (data.error || 'Failed to connect'), 'error');
    }
  })
  .catch(err => {
    toast('Server communication error', 'error');
  });
}

function goTab(name) {
  if (!name) return;
  document.querySelectorAll('.pane').forEach(p => p.classList.remove('on'));
  document.querySelectorAll('.sb-btn, .h-tab').forEach(b => b.classList.remove('on'));
  const pane = document.getElementById('pane-' + name);
  if (pane) pane.classList.add('on');
  document.querySelectorAll(`[data-tab="${name}"]`).forEach(b => b.classList.add('on'));
  if (name === 'graphs') setTimeout(initCharts, 120);
  if (name === 'map') setTimeout(initMap, 120);
  if (name === 'chat') setTimeout(() => $id('minput').focus(), 150);
}

function buildAgentNet() {
  $id('agentNet').innerHTML = Object.entries(AG).map(([k,a]) => `
    <div class="agent-pill" id="pill-${k}" data-query="Give me the full current report from the ${a.name}">
      <div class="ap-live"></div>
      <div class="ap-ico">${a.emoji}</div>
      <div class="ap-name">${a.name.replace(' Agent','')}</div>
      <div class="ap-bar"><div class="ap-fill" id="apf-${k}" style="width:0%"></div></div>
      <div class="ap-pct" id="app-${k}">—</div>
    </div>`).join('');
}

function buildAgentsPage() {
  $id('agentsGrid').innerHTML = Object.entries(AG).map(([k,a]) => `
    <div class="adc">
      <div class="adc-top">
        <div class="adc-ico">${a.emoji}</div>
        <div class="adc-info">
          <h3>${a.name}</h3>
          <div class="adc-key">${k}</div>
        </div>
        <div style="margin-left:auto" class="live-badge">ACTIVE</div>
      </div>
      <div class="adc-body">
        <div class="adc-desc">${a.desc}</div>
        <div style="margin-bottom:10px">
          <div style="display:flex;justify-content:space-between;font-size:9px;color:var(--tm);margin-bottom:4px">
            <span>Processing Load</span><span style="color:var(--c);font-family:'JetBrains Mono',monospace" id="dpv-${k}">—</span>
          </div>
          <div style="height:4px;background:rgba(255,255,255,.05);border-radius:3px;overflow:hidden">
            <div style="height:100%;background:linear-gradient(90deg,var(--c),var(--blue));border-radius:3px;transition:width 1.5s ease;width:0%" id="dpb-${k}"></div>
          </div>
        </div>
        <button class="btn-qa" data-query="Give me a full detailed report from the ${a.name}">QUERY ${a.name.toUpperCase()}</button>
      </div>
    </div>`).join('');

  const progHtml = Object.entries(AG).map(([k,a]) => `
    <div class="prog-row">
      <div class="pr-lbl"><span>${a.emoji}</span>${a.name}</div>
      <div class="pr-bar"><div class="pr-fill" id="lpb-${k}" style="width:0%;background:${a.col}"></div></div>
      <div class="pr-val" id="lpv-${k}">—</div>
    </div>`).join('');
  $id('agProgList').innerHTML = progHtml;
  $id('liveProgList').innerHTML = progHtml.replace(/id="lpb-/g,'id="lb2-').replace(/id="lpv-/g,'id="lv2-');
}

function buildCrList() {
  $id('crList').innerHTML = Object.entries(AG).map(([k,a]) => `
    <div class="cr-ai">
      <span class="cr-ico">${a.emoji}</span>
      <div><div class="cr-nm">${a.name}</div><div class="cr-st" id="crs-${k}">Active · 95%</div></div>
      <div class="cr-dot"></div>
    </div>`).join('');
}

function setProgress(k, pct) {
  agProg[k] = pct;
  const v = Math.round(pct) + '%';
  ['apf','dpb','lpb','lb2'].forEach(p => { const e = $id(p+'-'+k); if(e) e.style.width = v; });
  ['app','dpv','lpv','lv2'].forEach(p => { const e = $id(p+'-'+k); if(e) e.textContent = v; });
  const cs = $id('crs-'+k); if(cs) cs.textContent = 'Active · ' + v;
}
function refreshAllProg() { Object.keys(AG).forEach(k => setProgress(k, agProg[k])); }

function connectServer() {
  fetch(`${API_BASE}/api/status`, { signal: AbortSignal.timeout(4000) })
  .then(r => r.json())
  .then(data => {
    setOnline(true, data.gemini_connected);
    if (data.agents) Object.entries(data.agents).forEach(([k,v]) => setProgress(k, v.progress || 90));
    if (data.system) { setEl('st-dn', data.system.completed); setEl('st-pr', data.system.in_progress); setEl('st-ri', data.system.risk_index || '4.2'); }
    if (data.activity && data.activity.length) data.activity.slice(0, 10).forEach(e => addActivity(e, true));
    
    // Connect Socket.IO
    if (!socket && typeof io !== 'undefined') {
      try {
        socket = io(API_BASE, { transports:['websocket','polling'], timeout:5000 });
        socket.on('connect', () => setOnline(true, data.gemini_connected));
        socket.on('disconnect', () => setOnline(false, false));
        socket.on('agent_status_update', d => Object.entries(d).forEach(([k,v]) => { if(v.progress!==undefined) setProgress(k,v.progress); }));
        socket.on('activity_update', e => addActivity(e));
        socket.on('chat_response', d => { hideTyping(); appendOrcaMsg(d); });
      } catch(e) {}
    }
  })
  .catch(() => {
    setOnline(false, false);
  });
}

function setOnline(on, hasGemini) {
  const dot = $id('cdot'); const txt = $id('ctxt');
  if(dot) { dot.className = 'conn-dot ' + (on ? 'on' : 'off'); }
  if(txt) {
    if(on && hasGemini) txt.textContent = 'Gemini 2.0 Live';
    else if(on) txt.textContent = '7 Agents Live';
    else txt.textContent = 'Offline';
  }
}

function addActivity(entry, silent) {
  actLog.unshift(entry);
  if (actLog.length > 100) actLog.pop();
  const ag = AG[entry.agent] || {emoji:'🤖', col:'var(--c)', name: entry.name || 'Agent'};
  const html = `
    <div class="feed-item">
      <span class="fd-ico">${ag.emoji}</span>
      <div class="fd-body">
        <div class="fd-agent" style="color:${ag.col}">${entry.name || ag.name}</div>
        <div class="fd-msg">${entry.message}</div>
      </div>
      <span class="fd-time">${entry.timestamp || nowTime()}</span>
    </div>`;
  ['dashFeed','liveFeed'].forEach(id => {
    const el = $id(id); if (!el) return;
    el.insertAdjacentHTML('afterbegin', html);
    const items = el.querySelectorAll('.feed-item');
    if (id === 'dashFeed' && items.length > 8) items[items.length-1].remove();
    if (id === 'liveFeed' && items.length > 80) items[items.length-1].remove();
  });
}

const SUGS = {
  research: [
    'Analyze the SST anomaly pattern across the Indian Ocean',
    'Comprehensive storm dynamics report for Bay of Bengal',
    'Detailed biodiversity assessment for Lakshadweep reefs',
    'Route analysis and hazards: Chennai to Port Blair'
  ],
  fisher: [
    '🎣 Is it safe to go fishing today near the coast?',
    '🌊 How high are the waves? Are they dangerous?',
    '🐟 Where can I find the most fish today?',
    '⛈️ Any storms coming my way?'
  ]
};

function buildChatSugs() {
  const el = $id('csugs');
  el.innerHTML = SUGS[chatMode].map(s => `<button class="sug" data-query="${s}">${s}</button>`).join('');
}

function setMode(m) {
  chatMode = m;
  $id('btnR').classList.toggle('on', m === 'research');
  $id('btnF').classList.toggle('on', m === 'fisher');
  buildChatSugs();
}

function quickAsk(txt) {
  goTab('chat');
  setTimeout(() => { $id('minput').value = txt; sendMsg(); }, 200);
}

function sendMsg() {
  const inp = $id('minput');
  const q = inp.value.trim(); if (!q) return;
  inp.value = ''; inp.style.height = '';
  appendUserMsg(q);
  showTyping();

  fetch(`${API_BASE}/api/orchestrator/query`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query: q, mode: chatMode})
  })
  .then(r => r.json())
  .then(data => {
    hideTyping();
    appendOrcaMsg(data);
  })
  .catch(err => {
    hideTyping();
    toast('Server connection failed', 'error');
  });
}

function appendUserMsg(txt) {
  $id('chatMsgs').insertAdjacentHTML('beforeend', `
    <div class="msg usr">
      <div class="mav" style="font-size:9px;letter-spacing:-.5px">YOU</div>
      <div class="mbody">
        <div class="mbub">${esc(txt)}</div>
        <div class="mtime">${nowTime()}</div>
      </div>
    </div>`);
  scrollChat();
}

function appendOrcaMsg(data) {
  const n = data.agents_involved || 6;
  const isFisher = (data.mode === 'fisher' || chatMode === 'fisher');
  let content = '';

  const md = data.orchestrator_response || 'No response generated.';
  content = `<div class="md">${typeof marked !== 'undefined' ? marked.parse(md) : esc(md)}</div>`;

  const tags = data.agent_responses && data.agent_responses.length
    ? `<div class="atags">${data.agent_responses.map(ar => `<span class="atag">${ar.emoji || '🤖'} ${ar.name}</span>`).join('')}</div>` : '';

  $id('chatMsgs').insertAdjacentHTML('beforeend', `
    <div class="msg">
      <div class="mav">O</div>
      <div class="mbody">
        <div class="mname">ORCA AI <span class="mnote">${n} agents collaborated ${data.gemini_powered ? '• Gemini 2.0' : ''}</span></div>
        <div class="mbub">${content}${tags}</div>
        <div class="mtime">${nowTime()}</div>
      </div>
    </div>`);
  scrollChat();
  updateContribs(data.agent_responses);
}

function showTyping() {
  $id('typingRow').classList.add('on');
  $id('sendbtn').disabled = true;
  scrollChat();
}
function hideTyping() {
  $id('typingRow').classList.remove('on');
  $id('sendbtn').disabled = false;
}
function scrollChat() {
  const m = $id('chatMsgs');
  setTimeout(() => m.scrollTop = m.scrollHeight, 50);
}
function clearChat() {
  $id('chatMsgs').innerHTML = `<div class="msg"><div class="mav">O</div><div class="mbody"><div class="mname">ORCA AI</div><div class="mbub"><p>Chat cleared. Ask me anything about ocean safety, fishing, routes, or weather!</p></div><div class="mtime">${nowTime()}</div></div></div>`;
}

function updateContribs(responses) {
  const el = $id('crContrib'); if (!el || !responses || !responses.length) return;
  el.innerHTML = responses.map(r => {
    const col = AG[r.agent] ? AG[r.agent].col : 'var(--c)';
    return `<div style="display:flex;gap:7px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,.02)">
      <span style="font-size:15px">${r.emoji||'🤖'}</span>
      <div>
        <div style="font-size:10px;font-weight:700;color:${col}">${r.name}</div>
        <div style="font-size:9px;color:var(--tm);margin-top:2px">${esc((r.response||'').substring(0,100))}...</div>
      </div>
    </div>`;
  }).join('');
}

function initMiniChart() {
  const ctx = $id('miniChart'); if (!ctx || ctx._done) return; ctx._done = true;
  new Chart(ctx, {
    type:'line',
    data:{labels:['6h','5h','4h','3h','2h','1h','Now'],
      datasets:[{label:'SST °C',data:[28.1,28.2,28.0,28.3,28.5,28.4,28.4],
        borderColor:'#00ffdd',backgroundColor:'rgba(0,255,221,.08)',
        tension:.4,fill:true,pointRadius:3,pointBackgroundColor:'#00ffdd'}]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{display:false}},
      scales:{y:{min:27.5,max:29.5,grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'rgba(90,138,170,.7)',font:{size:9}}},
              x:{grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'rgba(90,138,170,.7)',font:{size:9}}}}}
  });
}

function initCharts() {
  if (chartsOK) return; chartsOK = true;
  Chart.defaults.color = 'rgba(90,138,170,.75)';
  Chart.defaults.borderColor = 'rgba(0,255,221,.06)';
  Chart.defaults.font = {family:'Space Grotesk,sans-serif', size:10};

  const mk = (id, cfg) => { const c=$id(id); if(c&&!c._done){new Chart(c,cfg);c._done=true;} };

  mk('sstChart',{type:'line',data:{labels:['Today','D2','D3','D4','D5','D6','D7'],datasets:[
    {label:'Bay of Bengal',data:[28.4,28.7,29.1,29.3,29.6,29.4,29.8],borderColor:'#00c8ff',backgroundColor:'rgba(0,200,255,.08)',tension:.4,fill:true,pointRadius:4},
    {label:'Arabian Sea',  data:[27.8,27.9,28.1,28.3,28.0,27.8,28.2],borderColor:'#00ffdd',backgroundColor:'rgba(0,255,221,.06)',tension:.4,fill:true,pointRadius:4},
    {label:'Lakshadweep',  data:[29.2,29.5,29.8,30.1,30.3,30.0,29.9],borderColor:'#ff3355',backgroundColor:'rgba(255,51,85,.06)',tension:.4,fill:true,pointRadius:4},
  ]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'top',labels:{padding:12,boxWidth:10}}},
    scales:{y:{grid:{color:'rgba(255,255,255,.04)'},title:{display:true,text:'°C',color:'rgba(90,138,170,.7)'}},x:{grid:{color:'rgba(255,255,255,.04)'}}}}});

  mk('waveChart',{type:'bar',data:{labels:['00:00','04:00','08:00','12:00','16:00','20:00'],datasets:[
    {label:'Wave Ht (m)',data:[1.8,2.1,2.4,2.8,3.1,2.6],backgroundColor:'rgba(0,200,255,.5)',borderColor:'#00c8ff',borderWidth:1,yAxisID:'y'},
    {label:'Wind (kn)',data:[12,15,18,22,25,20],type:'line',borderColor:'#ffaa00',backgroundColor:'rgba(255,170,0,.1)',tension:.4,yAxisID:'y1',pointRadius:4},
  ]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'top',labels:{padding:12,boxWidth:10}}},
    scales:{y:{type:'linear',position:'left',grid:{color:'rgba(255,255,255,.04)'},title:{display:true,text:'Wave Ht (m)',color:'rgba(90,138,170,.7)'}},
            y1:{type:'linear',position:'right',grid:{drawOnChartArea:false},title:{display:true,text:'Wind (kn)',color:'rgba(90,138,170,.7)'}},
            x:{grid:{color:'rgba(255,255,255,.04)'}}}}});

  mk('riskChart',{type:'radar',data:{labels:['Storm Risk','Pollution','Collision','Coral Stress','Rogue Wave','MPA Breach'],
    datasets:[{label:'Risk Index',data:[4.2,3.1,5.0,6.8,2.3,1.8],backgroundColor:'rgba(255,51,85,.15)',borderColor:'#ff3355',pointBackgroundColor:'#ff3355',pointRadius:5,borderWidth:2}]},
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
      scales:{r:{min:0,max:10,grid:{color:'rgba(255,255,255,.07)'},ticks:{color:'rgba(90,138,170,.5)',stepSize:2,backdropColor:'transparent'},
        pointLabels:{color:'rgba(200,232,245,.8)',font:{size:10}}}}}});

  mk('bioChart',{type:'bar',data:{labels:['Coral','Fish','Mammals','Crustaceans','Plankton','Zooplank','Seabirds'],
    datasets:[{label:'Biodiversity Index',data:[6.8,7.2,6.1,8.1,9.2,8.8,5.4],
      backgroundColor:['rgba(0,255,136,.7)','rgba(0,255,221,.7)','rgba(0,200,255,.7)','rgba(170,85,255,.7)','rgba(0,255,136,.5)','rgba(0,255,221,.5)','rgba(0,200,255,.5)'],
      borderRadius:4,borderColor:'rgba(255,255,255,.07)',borderWidth:1}]},
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
      scales:{y:{min:0,max:10,grid:{color:'rgba(255,255,255,.04)'}},x:{grid:{color:'rgba(255,255,255,.04)'}}}}});

  mk('agPie',{type:'doughnut',
    data:{labels:['Weather','Geofencing','Orchestrator','Risk/Safety','Route','Sea Temp','Biodiversity'],
      datasets:[{data:[18,12,22,15,14,11,8],
        backgroundColor:['rgba(0,200,255,.8)','rgba(0,255,221,.8)','rgba(170,85,255,.8)','rgba(255,51,85,.8)','rgba(255,170,0,.8)','rgba(0,200,255,.6)','rgba(0,255,136,.8)'],
        borderColor:'rgba(2,8,16,.8)',borderWidth:2,hoverOffset:8}]},
    options:{responsive:true,maintainAspectRatio:false,cutout:'58%',
      plugins:{legend:{position:'right',labels:{padding:12,boxWidth:9}}}}});

  mk('regChart',{type:'bar',
    data:{labels:['Gulf of Mannar','Palk Bay','BoB NW','BoB NE','Arab Sea N','Arab Sea S','Lakshadweep','Andaman'],
      datasets:[
        {label:'Current (°C)',data:[29.1,28.6,28.4,30.1,27.8,28.5,29.8,28.9],backgroundColor:'rgba(0,200,255,.6)',borderColor:'#00c8ff',borderRadius:4,borderWidth:1},
        {label:'Baseline (°C)',data:[27.9,27.4,27.2,28.5,26.8,27.4,28.1,27.7],backgroundColor:'rgba(0,255,221,.3)',borderColor:'#00ffdd',borderRadius:4,borderWidth:1}
      ]},
    options:{responsive:true,maintainAspectRatio:false,indexAxis:'y',
      plugins:{legend:{position:'top',labels:{padding:12,boxWidth:9}}},
      scales:{x:{grid:{color:'rgba(255,255,255,.04)'},title:{display:true,text:'°C',color:'rgba(90,138,170,.7)'}},
              y:{grid:{color:'rgba(255,255,255,.04)'}}}}});
}

const ZONES = [
  {l:'Gulf of Mannar MPA',x:.14,y:.68,r:46,c:'#ff3355',t:'MPA'},
  {l:'Lakshadweep Reserve',x:.07,y:.38,r:36,c:'#ffaa00',t:'CAUTION'},
  {l:'Andaman Biosphere', x:.82,y:.32,r:42,c:'#ff3355',t:'MPA'},
  {l:'Palk Bay Sanctuary', x:.21,y:.58,r:28,c:'#ffaa00',t:'CAUTION'},
  {l:'Bay of Bengal Route',x:.52,y:.44,r:53,c:'#00ffdd',t:'SAFE'},
  {l:'Arabian Sea Route',  x:.25,y:.40,r:43,c:'#00ffdd',t:'SAFE'},
  {l:'Storm Cell Alpha',   x:.67,y:.20,r:30,c:'#0088ff',t:'STORM'},
  {l:'Storm Cell Beta',    x:.44,y:.13,r:20,c:'#0088ff',t:'STORM'},
  {l:'Tuna Aggregation',   x:.58,y:.65,r:32,c:'#00ff88',t:'BIODIV'},
  {l:'Whale Migration',    x:.33,y:.72,r:26,c:'#00ff88',t:'BIODIV'},
  {l:'Coral Hotspot',      x:.72,y:.76,r:22,c:'#00ff88',t:'BIODIV'},
];
const WPS = [{l:'Chennai',x:.21,y:.52},{l:'WP-1',x:.38,y:.47},{l:'WP-2',x:.56,y:.43},{l:'Andaman',x:.80,y:.38}];

function buildZoneList() {
  $id('zoneList').innerHTML = ZONES.map(z =>
    `<div class="zli"><div class="zli-dot" style="background:${z.c}"></div><div class="zli-name">${z.l}</div><span class="zli-type" style="background:${z.c}18;color:${z.c}">${z.t}</span></div>`
  ).join('');
}

function initMap() {
  const canvas = $id('mapCanvas'); if (!canvas) return;
  if (mapAF) { cancelAnimationFrame(mapAF); mapAF = null; }
  const W = canvas.parentElement.clientWidth - 2;
  const H = Math.min(480, window.innerHeight - 220);
  canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext('2d');

  function frame() {
    mapTick++;
    const bg = ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#020810'); bg.addColorStop(1,'#061528');
    ctx.fillStyle = bg; ctx.fillRect(0,0,W,H);
    
    ctx.strokeStyle = 'rgba(0,255,221,.04)'; ctx.lineWidth = 1;
    for (let x=0;x<W;x+=60) { ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke(); }
    for (let y=0;y<H;y+=60) { ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke(); }
    
    // Radar sweep
    const sweep = (mapTick * 0.01) % (Math.PI * 2);
    const cx = W * 0.5, cy = H * 0.5;
    ctx.save();
    ctx.translate(cx,cy);
    ctx.rotate(sweep);
    const sg = ctx.createLinearGradient(0,0,W*.6,0);
    sg.addColorStop(0,'rgba(0,255,221,.15)');
    sg.addColorStop(1,'rgba(0,255,221,0)');
    ctx.fillStyle = sg;
    ctx.beginPath();ctx.moveTo(0,0);
    ctx.arc(0,0,W*.6,-Math.PI/8,Math.PI/8);
    ctx.closePath();ctx.fill();
    ctx.restore();
    
    ZONES.forEach(z => {
      const px=z.x*W, py=z.y*H;
      const pulse = 1 + .05 * Math.sin(mapTick*.03 + z.x*4);
      const zg = ctx.createRadialGradient(px,py,0,px,py,z.r*pulse*1.5);
      zg.addColorStop(0,z.c+'44'); zg.addColorStop(1,z.c+'00');
      ctx.fillStyle=zg; ctx.beginPath(); ctx.arc(px,py,z.r*pulse*1.5,0,Math.PI*2); ctx.fill();
      const al = .15 + .08*Math.sin(mapTick*.025+z.y*3);
      ctx.strokeStyle = z.c + Math.round(al*255).toString(16).padStart(2,'0');
      ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(px,py,z.r*pulse,0,Math.PI*2); ctx.stroke();
      if (z.t==='STORM'||z.t==='MPA') {
        const rp = (mapTick*1.2)%70;
        const ra = Math.max(0,.3-.3*rp/70);
        ctx.strokeStyle=z.c+Math.round(ra*255).toString(16).padStart(2,'0');
        ctx.lineWidth=1; ctx.beginPath(); ctx.arc(px,py,z.r+rp,0,Math.PI*2); ctx.stroke();
      }
      ctx.fillStyle=z.c; ctx.font='bold 9px Space Grotesk,sans-serif'; ctx.textAlign='center';
      ctx.fillText(z.l,px,py+z.r+14);
    });

    ctx.setLineDash([4,4]); ctx.strokeStyle='rgba(0,255,221,.5)'; ctx.lineWidth=1.5;
    ctx.beginPath();
    WPS.forEach((wp,i) => { const px=wp.x*W,py=wp.y*H; i===0?ctx.moveTo(px,py):ctx.lineTo(px,py); });
    ctx.stroke(); ctx.setLineDash([]);
    
    const tot=WPS.length-1;
    const prog=((mapTick*.2)%(tot*100))/100;
    const seg=Math.floor(prog)%tot; const t=prog-Math.floor(prog);
    const wA=WPS[seg],wB=WPS[(seg+1)%WPS.length];
    const sx=(wA.x+(wB.x-wA.x)*t)*W,sy=(wA.y+(wB.y-wA.y)*t)*H;
    const vg=ctx.createRadialGradient(sx,sy,0,sx,sy,18);
    vg.addColorStop(0,'rgba(170,85,255,.7)'); vg.addColorStop(1,'rgba(170,85,255,0)');
    ctx.fillStyle=vg; ctx.beginPath(); ctx.arc(sx,sy,18,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#aa55ff'; ctx.beginPath(); ctx.arc(sx,sy,5,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle='rgba(255,255,255,.8)'; ctx.lineWidth=1.5; ctx.stroke();
    
    WPS.forEach(wp => {
      const px=wp.x*W,py=wp.y*H;
      ctx.fillStyle='rgba(0,255,221,.9)'; ctx.beginPath(); ctx.arc(px,py,4,0,Math.PI*2); ctx.fill();
      ctx.fillStyle='rgba(200,232,245,.9)'; ctx.font='10px Space Grotesk,sans-serif'; ctx.textAlign='center';
      ctx.fillText(wp.l,px,py-10);
    });
    mapAF = requestAnimationFrame(frame);
  }
  frame();
}

setInterval(() => {
  const r = (a,b) => (a+Math.random()*(b-a)).toFixed(1);
  setEl('m-sst', r(28.0,29.3)+'°C');
  setEl('m-wave', r(1.6,3.2)+'m');
  setEl('m-wind', Math.round(12+Math.random()*16)+' kn');
}, 4500);

function toast(msg, type) {
  const w = $id('toasts');
  const t = document.createElement('div');
  t.className = 'toast ' + (type||'info');
  const icons = {success:'✅',warn:'⚠️',info:'◎',error:'❌'};
  t.innerHTML = `<span>${icons[type]||'◎'}</span><span>${msg}</span>`;
  w.appendChild(t);
  setTimeout(() => t.classList.add('show'), 10);
  setTimeout(() => { t.classList.remove('show'); setTimeout(() => t.remove(), 400); }, 4000);
}

function $id(id) { return document.getElementById(id); }
function setEl(id, v) { const e=$id(id); if(e) e.textContent=v; }
function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function nowTime() {
  return new Date().toLocaleTimeString('en-IN',{hour12:false,timeZone:'Asia/Kolkata',hour:'2-digit',minute:'2-digit',second:'2-digit'});
}
</script>
</body>
</html>
'''

with open(r"C:\ORCA\index.html", "a", encoding="utf-8") as f:
    f.write(js_code)

print("Updated index.html completed.")
