/* ════════════════════════════════════════════════════════════════
   ORCA AI — app.js
   Unified frontend: Socket.IO, Chart.js, Canvas Map, Chat, Live Feed
   ════════════════════════════════════════════════════════════════ */
'use strict';

// ─── Agent Registry ───────────────────────────────────────────────────────────
const AGENTS = {
  weather:       { name:'Weather Agent',         emoji:'🌤️', color:'var(--electric)', col:'col-electric', key:'weather',       desc:'Storm tracking, wind, wave & atmospheric forecasting' },
  geofencing:    { name:'Geofencing Agent',       emoji:'🗺️', color:'var(--teal)',     col:'col-teal',     key:'geofencing',    desc:'MPA boundaries, vessel zones, exclusion enforcement' },
  orchestrator:  { name:'Orchestrator Agent',     emoji:'🧠', color:'var(--purple)',   col:'col-purple',   key:'orchestrator',  desc:'Routes and synthesizes all agent intelligence' },
  risk_safety:   { name:'Risk & Safety Agent',    emoji:'⚠️', color:'var(--coral)',    col:'col-coral',    key:'risk_safety',   desc:'Environmental risk, pollution, vessel safety' },
  route_planner: { name:'Route Planner Agent',    emoji:'🧭', color:'var(--amber)',    col:'col-amber',    key:'route_planner', desc:'Optimal routing, waypoints, fuel efficiency' },
  sea_temp:      { name:'Sea Temp Agent',         emoji:'🌡️', color:'var(--electric)', col:'col-electric', key:'sea_temp',      desc:'SST prediction, thermal mapping, bleaching risk' },
  biodiversity:  { name:'Biodiversity Agent',     emoji:'🐋', color:'var(--emerald)',  col:'col-emerald',  key:'biodiversity',  desc:'Species tracking, coral health, marine ecosystem' },
};

// ─── State ─────────────────────────────────────────────────────────────────────
let socket = null;
let agentProgress = {};
let activityLog = [];
let chatMode = 'research';
let charts = {};
let mapAF = null;
let mapTick = 0;
let currentPane = 'dashboard';

// ─── Boot ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  startClock();
  buildAgentBar();
  buildAgentProgressList();
  buildAgentDetailCards();
  buildAgentMiniList();
  buildChatSuggestions();
  buildZoneList();
  document.getElementById('welcomeTime').textContent = nowTime();
  Object.keys(AGENTS).forEach(k => { agentProgress[k] = 60 + Math.random()*30; });
  refreshAllProgress();
  connectSocket();
  fetchStatus();
  // Init charts once graphs tab is first opened
});

// ─── Clock ─────────────────────────────────────────────────────────────────────
function startClock() {
  const el = document.getElementById('clk');
  const tick = () => {
    const now = new Date();
    el.textContent = now.toLocaleString('en-IN',{timeZone:'Asia/Kolkata',hour12:false,hour:'2-digit',minute:'2-digit',second:'2-digit'}) + ' IST';
  };
  tick(); setInterval(tick, 1000);
}

// ─── Tab Navigation ─────────────────────────────────────────────────────────────
function goTab(name, sbBtn) {
  document.querySelectorAll('.pane').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.sb-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.hdr-tab').forEach(b => b.classList.remove('active'));
  document.getElementById('pane-' + name).classList.add('active');
  if (sbBtn) sbBtn.classList.add('active');
  // Sync header tabs
  document.querySelectorAll('.hdr-tab').forEach(b => {
    if (b.textContent.toLowerCase().includes(name === 'graphs' ? 'analyt' : name)) b.classList.add('active');
  });
  currentPane = name;
  if (name === 'graphs') setTimeout(initCharts, 100);
  if (name === 'map') setTimeout(initMap, 100);
  if (name === 'chat') setTimeout(() => { document.getElementById('msgInput').focus(); }, 150);
}

// ─── Agent Bar (Dashboard) ─────────────────────────────────────────────────────
function buildAgentBar() {
  const bar = document.getElementById('agentBar');
  bar.innerHTML = Object.entries(AGENTS).map(([k,a]) => `
    <div class="agent-pill" id="pill-${k}">
      <div class="agent-pill-emoji">${a.emoji}</div>
      <div class="agent-pill-name">${a.name.replace(' Agent','')}</div>
      <div class="agent-pill-prog"><div class="agent-pill-fill" id="pfill-${k}" style="width:0%;background:${a.color}"></div></div>
      <div class="agent-pill-pct" id="ppct-${k}">—</div>
    </div>
  `).join('');
}

function buildAgentProgressList() {
  const el = document.getElementById('agentProgressList');
  el.innerHTML = Object.entries(AGENTS).map(([k,a]) => `
    <div class="prog-row">
      <div class="prog-label">${a.emoji} ${a.name}</div>
      <div class="prog-bar"><div class="prog-fill teal" id="lp-${k}" style="width:0%;background:${a.color}"></div></div>
      <div class="prog-val" id="lpv-${k}">—</div>
    </div>
  `).join('');
}

function buildAgentDetailCards() {
  const el = document.getElementById('agentDetailCards');
  el.innerHTML = Object.entries(AGENTS).map(([k,a]) => `
    <div class="card">
      <div class="card-header" style="color:${a.color}">${a.emoji} ${a.name.replace(' Agent','')}</div>
      <div class="card-body">
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:10px">${a.desc}</div>
        <div class="prog-row" style="border:none;padding:0">
          <div class="prog-bar"><div class="prog-fill" id="dp-${k}" style="width:0%;background:${a.color}"></div></div>
          <div class="prog-val" id="dpv-${k}">—</div>
        </div>
        <div style="font-size:10px;color:var(--text-muted);margin-top:8px">Status: <span style="color:var(--emerald);font-weight:700">ACTIVE</span></div>
        <button class="sug-btn" style="margin-top:8px;width:100%;justify-content:center" onclick="quickAsk('What is the ${a.name} reporting right now?')">Query Agent</button>
      </div>
    </div>
  `).join('');
}

function buildAgentMiniList() {
  const el = document.getElementById('agentMiniList');
  el.innerHTML = Object.entries(AGENTS).map(([k,a]) => `
    <div class="agent-mini-item">
      <div class="ami-emoji">${a.emoji}</div>
      <div class="ami-info">
        <div class="ami-name">${a.name}</div>
        <div class="ami-status" id="ami-s-${k}">Active · <span id="ami-p-${k}">—</span></div>
      </div>
      <div class="ami-dot"></div>
    </div>
  `).join('');
}

function refreshAllProgress() {
  Object.keys(AGENTS).forEach(k => setProgress(k, agentProgress[k] || 70));
}

function setProgress(k, pct) {
  agentProgress[k] = pct;
  const v = Math.round(pct) + '%';
  ['pfill','lp','dp'].forEach(pfx => {
    const el = document.getElementById(pfx+'-'+k);
    if (el) el.style.width = v;
  });
  ['ppct','lpv','dpv'].forEach(pfx => {
    const el = document.getElementById(pfx+'-'+k);
    if (el) el.textContent = v;
  });
  const ap = document.getElementById('ami-p-'+k);
  if (ap) ap.textContent = v;
}

// ─── Chat Suggestions ──────────────────────────────────────────────────────────
const RESEARCH_SUGS = [
  'Analyze the current SST anomaly pattern in the Indian Ocean',
  'What is the detailed biodiversity assessment for Lakshadweep?',
  'Provide a comprehensive route analysis from Chennai to Port Blair',
  'What are the storm dynamics in the Bay of Bengal?',
];
const FISHER_SUGS = [
  '🎣 Is it safe to go fishing today?',
  '🌊 How are the waves near the coast?',
  '🐟 Where are the fish right now?',
  '⛈️ Any storms coming?',
];

function buildChatSuggestions() {
  const el = document.getElementById('chatSugs');
  const sugs = chatMode === 'fisher' ? FISHER_SUGS : RESEARCH_SUGS;
  el.innerHTML = sugs.map(s => `<button class="sug-btn" onclick="sendSug('${s.replace(/'/g,"\\'")}')">  ${s}</button>`).join('');
}

function setMode(mode) {
  chatMode = mode;
  document.getElementById('btnResearch').classList.toggle('active', mode==='research');
  document.getElementById('btnFisher').classList.toggle('active', mode==='fisher');
  buildChatSuggestions();
  // Update chat layout class
  const msgs = document.getElementById('chatMsgs');
  msgs.className = 'chat-msgs mode-' + mode;
}

// ─── Socket.IO ─────────────────────────────────────────────────────────────────
function connectSocket() {
  try {
    socket = io('http://localhost:5000', { transports:['websocket','polling'], timeout:5000 });
    socket.on('connect', () => { setOnline(true); toast('Connected to ORCA AI server', 'success'); });
    socket.on('disconnect', () => setOnline(false));
    socket.on('agent_status_update', data => {
      Object.entries(data).forEach(([k,v]) => { if (v.progress !== undefined) setProgress(k, v.progress); });
    });
    socket.on('activity_update', entry => addActivity(entry));
    socket.on('agent_typing', d => {
      document.getElementById('typingRow').classList.add('visible');
      document.getElementById('typingLbl').textContent = (AGENTS[d.agent]&&AGENTS[d.agent].name||'Agent') + ' analyzing...';
    });
    socket.on('chat_response', data => { hideTyping(); appendOrcaMsg(data); });
  } catch(e) { setOnline(false); }
}

function setOnline(on) {
  document.getElementById('statusDot').className = 'hdr-status-dot ' + (on?'online':'offline');
  document.getElementById('statusTxt').textContent = on ? 'All Systems Live' : 'Offline Mode';
}

function fetchStatus() {
  fetch('http://localhost:5000/api/status')
    .then(r=>r.json())
    .then(data => {
      setOnline(true);
      if (data.agents) Object.entries(data.agents).forEach(([k,v]) => setProgress(k, v.progress||0));
      if (data.system) { document.getElementById('st-done').textContent=data.system.completed; document.getElementById('st-inprog').textContent=data.system.in_progress; document.getElementById('st-risk').textContent='4.2'; }
      if (data.activity) data.activity.forEach(e=>addActivity(e,true));
    })
    .catch(() => { setOnline(false); toast('Server offline — Demo mode active','warn'); simulateDemo(); });
}

function doRefresh() { fetchStatus(); toast('Refreshed','info'); }

function simulateDemo() {
  Object.keys(AGENTS).forEach(k => setProgress(k, 60+Math.random()*35));
  const demos=[
    {agent:'weather',name:'Weather Agent',message:'Scanning Bay of Bengal — tropical system developing'},
    {agent:'sea_temp',name:'Sea Temp Agent',message:'SST anomaly +1.4deg detected — coral bleaching watch'},
    {agent:'biodiversity',name:'Biodiversity Agent',message:'3 blue whale pods tracked in Arabian Sea'},
    {agent:'route_planner',name:'Route Planner Agent',message:'Optimal Chennai-Andaman route recalculated'},
    {agent:'geofencing',name:'Geofencing Agent',message:'MPA boundary check complete — 14 zones active'},
    {agent:'risk_safety',name:'Risk Safety Agent',message:'Risk index: 4.2/10 (Moderate) — monitoring'},
    {agent:'orchestrator',name:'Orchestrator Agent',message:'All agents synchronized — intelligence ready'},
  ];
  demos.forEach(function(d,i){setTimeout(function(){addActivity(Object.assign({},d,{timestamp:nowTime()}));},i*1200);});
  document.getElementById('st-done').textContent='68';
  document.getElementById('st-inprog').textContent='24';
  document.getElementById('st-risk').textContent='4.2';
}

function addActivity(entry, silent) {
  activityLog.unshift(entry);
  if (activityLog.length>100) activityLog.pop();
  var a = AGENTS[entry.agent] || {emoji:'🤖',col:'col-teal',name:entry.name||'Agent'};
  var html = '<div class="activity-item"><div class="act-emoji">'+a.emoji+'</div><div class="act-body"><div class="act-agent '+a.col+'">'+(entry.name||a.name)+'</div><div class="act-msg">'+entry.message+'</div></div><div class="act-time">'+(entry.timestamp||nowTime())+'</div></div>';
  ['dashActivity','fullActivity'].forEach(function(id){
    var el=document.getElementById(id);
    if(el){
      el.insertAdjacentHTML('afterbegin',html);
      var items=el.querySelectorAll('.activity-item');
      if(id==='dashActivity'&&items.length>8) items[items.length-1].remove();
      if(id==='fullActivity'&&items.length>100) items[items.length-1].remove();
    }
  });
}
function clearActivity(){activityLog=[];['dashActivity','fullActivity'].forEach(function(id){var el=document.getElementById(id);if(el)el.innerHTML='';});}

// ─── Chat ───────────────────────────────────────────────────────────────────────
function onKey(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendMsg();}}
function autoh(el){el.style.height='auto';el.style.height=Math.min(el.scrollHeight,120)+'px';}
function sendSug(txt){document.getElementById('msgInput').value=txt;sendMsg();}
function quickAsk(txt){goTab('chat',document.getElementById('sb-chat'));setTimeout(function(){document.getElementById('msgInput').value=txt;sendMsg();},200);}

function sendMsg() {
  var inp=document.getElementById('msgInput');
  var q=inp.value.trim(); if(!q) return;
  inp.value=''; inp.style.height='';
  appendUserMsg(q);
  showTyping();
  if(socket&&socket.connected){
    socket.emit('chat_message',{message:q,mode:chatMode});
  } else {
    fetch('http://localhost:5000/api/orchestrator/query',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({query:q,mode:chatMode})
    })
    .then(function(r){return r.json();})
    .then(function(data){hideTyping();appendOrcaMsg(data);})
    .catch(function(){hideTyping();appendOrcaMsg({orchestrator_response:'Could not reach ORCA server. Please run: python server.py',agent_responses:[],agents_involved:0});});
  }
}

function appendUserMsg(text){
  var msgs=document.getElementById('chatMsgs');
  msgs.insertAdjacentHTML('beforeend','<div class="msg user"><div class="msg-avatar">You</div><div class="msg-body"><div class="msg-bubble">'+esc(text)+'</div><div class="msg-time">'+nowTime()+'</div></div></div>');
  scrollMsgs();
}

function appendOrcaMsg(data){
  var msgs=document.getElementById('chatMsgs');
  var n=data.agents_involved||0;
  var isFisher=chatMode==='fisher';
  var responseHtml='';

  if(isFisher){
    var plain=(data.orchestrator_response||'').replace(/\*\*/g,'').replace(/\*/g,'').replace(/#+\s/g,'').replace(/\n\n/g,' ');
    var sents=plain.split(/[.!]/g).filter(function(s){return s.trim().length>10;}).slice(0,3);
    var simpleAnswer=sents.join('. ').trim()+'.';
    responseHtml='<div class="quick-answer-box"><div class="qa-label">ORCA Answer for You</div><div class="qa-text">'+simpleAnswer+'</div></div>';
    if(data.agent_responses&&data.agent_responses.length){
      responseHtml+='<div style="margin-top:10px;font-size:11px;color:var(--text-muted)">From our agents:</div>';
      data.agent_responses.forEach(function(ar){
        var col=AGENTS[ar.agent]&&AGENTS[ar.agent].color||'var(--teal)';
        responseHtml+='<div style="margin-top:6px;padding:8px;background:rgba(255,255,255,0.03);border-radius:8px;border:1px solid rgba(255,255,255,0.05)"><span style="color:'+col+';font-size:11px;font-weight:700">'+(ar.emoji||'')+'&nbsp;'+ar.name+'</span><br><span style="font-size:11px;color:var(--text-secondary)">'+(ar.response||'').substring(0,180)+'...</span></div>';
      });
    }
  } else {
    var md=data.orchestrator_response||'';
    responseHtml='<div class="md-out">'+(typeof marked!=='undefined'?marked.parse(md):esc(md))+'</div>';
  }

  var agentTags='';
  if(data.agent_responses&&data.agent_responses.length){
    agentTags='<div class="msg-agents-used">'+data.agent_responses.map(function(ar){return '<span class="agent-tag">'+(ar.emoji||'')+'&nbsp;'+ar.name+'</span>';}).join('')+'</div>';
  }

  msgs.insertAdjacentHTML('beforeend','<div class="msg orca"><div class="msg-avatar">O</div><div class="msg-body"><div class="msg-name">ORCA AI <span class="agents-tag">'+n+' agents collaborated</span></div><div class="msg-bubble">'+responseHtml+agentTags+'</div><div class="msg-time">'+nowTime()+'</div></div></div>');
  scrollMsgs();
  updateLastContributions(data.agent_responses);
  if(n>0) addActivity({agent:'orchestrator',name:'Orchestrator Agent',message:'Synthesized '+n+'-agent response',timestamp:nowTime()});
}

function showTyping(){document.getElementById('typingRow').classList.add('visible');document.getElementById('sendBtn').disabled=true;document.getElementById('typingLbl').textContent='All 7 agents analyzing...';scrollMsgs();}
function hideTyping(){document.getElementById('typingRow').classList.remove('visible');document.getElementById('sendBtn').disabled=false;}
function scrollMsgs(){var el=document.getElementById('chatMsgs');setTimeout(function(){el.scrollTop=el.scrollHeight;},60);}
function clearChat(){var m=document.getElementById('chatMsgs');m.innerHTML='<div class="msg orca"><div class="msg-avatar">O</div><div class="msg-body"><div class="msg-name">ORCA AI</div><div class="msg-bubble"><p>Chat cleared. How can ORCA assist you?</p></div><div class="msg-time">'+nowTime()+'</div></div></div>';}
function updateLastContributions(responses){
  var el=document.getElementById('lastContributions');
  if(!el||!responses||!responses.length) return;
  el.innerHTML=responses.map(function(r){
    var col=AGENTS[r.agent]&&AGENTS[r.agent].color||'var(--teal)';
    return '<div style="display:flex;gap:7px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.03)"><span style="font-size:15px">'+(r.emoji||'🤖')+'</span><div><div style="font-size:11px;font-weight:600;color:'+col+'">'+r.name+'</div><div style="font-size:10px;color:var(--text-muted);margin-top:2px">'+(r.response||'').substring(0,100)+'...</div></div></div>';
  }).join('');
}


// ─── Charts ────────────────────────────────────────────────────────────────────
var chartsInit=false;
function initCharts(){
  if(chartsInit) return; chartsInit=true;
  Chart.defaults.color='rgba(120,180,210,0.7)';
  Chart.defaults.borderColor='rgba(0,212,170,0.08)';
  Chart.defaults.font={family:'Inter,sans-serif',size:11};

  // SST 7-day
  var sstCtx=document.getElementById('sstChart');
  if(sstCtx){
    charts.sst=new Chart(sstCtx.getContext('2d'),{
      type:'line',
      data:{
        labels:['Today','Day 2','Day 3','Day 4','Day 5','Day 6','Day 7'],
        datasets:[
          {label:'Bay of Bengal',data:[28.4,28.7,29.1,29.3,29.6,29.4,29.8],borderColor:'#00b4ff',backgroundColor:'rgba(0,180,255,0.08)',tension:0.4,fill:true,pointBackgroundColor:'#00b4ff',pointRadius:4},
          {label:'Arabian Sea',data:[27.8,27.9,28.1,28.3,28.0,27.8,28.2],borderColor:'#00d4aa',backgroundColor:'rgba(0,212,170,0.06)',tension:0.4,fill:true,pointBackgroundColor:'#00d4aa',pointRadius:4},
          {label:'Lakshadweep',data:[29.2,29.5,29.8,30.1,30.3,30.0,29.9],borderColor:'#ff5252',backgroundColor:'rgba(255,82,82,0.06)',tension:0.4,fill:true,pointBackgroundColor:'#ff5252',pointRadius:4},
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'top',labels:{padding:12,boxWidth:10}}},scales:{y:{grid:{color:'rgba(255,255,255,0.04)'},title:{display:true,text:'Temperature (°C)'}},x:{grid:{color:'rgba(255,255,255,0.04)'}}}}
    });
  }

  // Wave + Wind
  var waveCtx=document.getElementById('waveChart');
  if(waveCtx){
    charts.wave=new Chart(waveCtx.getContext('2d'),{
      type:'bar',
      data:{
        labels:['00:00','04:00','08:00','12:00','16:00','20:00'],
        datasets:[
          {label:'Wave Ht (m)',data:[1.8,2.1,2.4,2.8,3.1,2.6],backgroundColor:'rgba(0,180,255,0.5)',borderColor:'#00b4ff',borderWidth:1,yAxisID:'y'},
          {label:'Wind (kn)',data:[12,15,18,22,25,20],type:'line',borderColor:'#ffb300',backgroundColor:'rgba(255,179,0,0.1)',tension:0.4,yAxisID:'y1',pointRadius:4,pointBackgroundColor:'#ffb300'}
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'top',labels:{padding:12,boxWidth:10}}},scales:{y:{type:'linear',position:'left',grid:{color:'rgba(255,255,255,0.04)'},title:{display:true,text:'Wave Ht (m)'}},y1:{type:'linear',position:'right',grid:{drawOnChartArea:false},title:{display:true,text:'Wind (knots)'}},x:{grid:{color:'rgba(255,255,255,0.04)'}}}}
    });
  }

  // Risk Chart
  var riskCtx=document.getElementById('riskChart');
  if(riskCtx){
    charts.risk=new Chart(riskCtx.getContext('2d'),{
      type:'radar',
      data:{
        labels:['Storm Risk','Pollution','Vessel Collision','Coral Stress','Rogue Wave','MPA Breach'],
        datasets:[{
          label:'Current Risk Index',
          data:[4.2,3.1,5.0,6.8,2.3,1.8],
          backgroundColor:'rgba(255,82,82,0.15)',borderColor:'#ff5252',pointBackgroundColor:'#ff5252',pointRadius:4,
          borderWidth:2
        }]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
        scales:{r:{min:0,max:10,grid:{color:'rgba(255,255,255,0.08)'},ticks:{color:'rgba(120,180,210,0.5)',stepSize:2},pointLabels:{color:'rgba(220,240,251,0.8)',font:{size:10}}}}}
    });
  }

  // Biodiversity
  var bioCtx=document.getElementById('bioChart');
  if(bioCtx){
    charts.bio=new Chart(bioCtx.getContext('2d'),{
      type:'bar',
      data:{
        labels:['Coral','Fish','Mammals','Crustaceans','Phytoplankton','Zooplankton','Seabirds'],
        datasets:[{
          label:'Biodiversity Index',
          data:[6.8,7.2,6.1,8.1,9.2,8.8,5.4],
          backgroundColor:['rgba(0,230,118,0.7)','rgba(0,212,170,0.7)','rgba(0,180,255,0.7)','rgba(155,107,255,0.7)','rgba(0,230,118,0.5)','rgba(0,212,170,0.5)','rgba(0,180,255,0.5)'],
          borderColor:'rgba(255,255,255,0.1)',borderWidth:1,borderRadius:5
        }]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{min:0,max:10,grid:{color:'rgba(255,255,255,0.04)'}},x:{grid:{color:'rgba(255,255,255,0.04)'}}}}
    });
  }

  // Agent Pie
  var pieCtx=document.getElementById('agentPieChart');
  if(pieCtx){
    charts.pie=new Chart(pieCtx.getContext('2d'),{
      type:'doughnut',
      data:{
        labels:['Weather','Geofencing','Orchestrator','Risk/Safety','Route Planner','Sea Temp','Biodiversity'],
        datasets:[{data:[18,12,22,15,14,11,8],backgroundColor:['rgba(0,180,255,0.8)','rgba(0,212,170,0.8)','rgba(155,107,255,0.8)','rgba(255,82,82,0.8)','rgba(255,179,0,0.8)','rgba(0,180,255,0.6)','rgba(0,230,118,0.8)'],borderColor:'rgba(4,12,24,0.8)',borderWidth:2,hoverOffset:8}]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'right',labels:{padding:14,boxWidth:10,font:{size:11}}}},cutout:'58%'}
    });
  }

  // Regional Temp Comparison
  var regCtx=document.getElementById('regionChart');
  if(regCtx){
    charts.region=new Chart(regCtx.getContext('2d'),{
      type:'bar',
      data:{
        labels:['Gulf of Mannar','Palk Bay','Bay of Bengal NW','Bay of Bengal NE','Arabian Sea N','Arabian Sea S','Lakshadweep','Andaman Sea'],
        datasets:[
          {label:'Current Temp (°C)',data:[29.1,28.6,28.4,30.1,27.8,28.5,29.8,28.9],backgroundColor:'rgba(0,180,255,0.6)',borderColor:'#00b4ff',borderWidth:1,borderRadius:4},
          {label:'Baseline (°C)',data:[27.9,27.4,27.2,28.5,26.8,27.4,28.1,27.7],backgroundColor:'rgba(0,212,170,0.35)',borderColor:'#00d4aa',borderWidth:1,borderRadius:4}
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,indexAxis:'y',plugins:{legend:{position:'top',labels:{padding:12,boxWidth:10}}},scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},title:{display:true,text:'Temperature (°C)'}},y:{grid:{color:'rgba(255,255,255,0.04)'}}}}
    });
  }

  // Mini SST chart (dashboard)
  var miniCtx=document.getElementById('miniChart');
  if(miniCtx){
    charts.mini=new Chart(miniCtx.getContext('2d'),{
      type:'line',
      data:{
        labels:['6h ago','5h','4h','3h','2h','1h','Now'],
        datasets:[{label:'SST (°C)',data:[28.1,28.2,28.0,28.3,28.5,28.4,28.4],borderColor:'#00d4aa',backgroundColor:'rgba(0,212,170,0.1)',tension:0.4,fill:true,pointBackgroundColor:'#00d4aa',pointRadius:3}]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{min:27.5,max:29,grid:{color:'rgba(255,255,255,0.04)'}},x:{grid:{color:'rgba(255,255,255,0.04)'}}}}
    });
  }
}

// ─── Ocean Map ──────────────────────────────────────────────────────────────────
var MAP_ZONES=[
  {label:'Gulf of Mannar MPA',x:0.14,y:0.68,r:48,color:'#ff5252',type:'MPA'},
  {label:'Lakshadweep Reserve',x:0.07,y:0.38,r:38,color:'#ffb300',type:'CAUTION'},
  {label:'Andaman Biosphere',x:0.82,y:0.32,r:44,color:'#ff5252',type:'MPA'},
  {label:'Palk Bay Sanctuary',x:0.21,y:0.58,r:30,color:'#ffb300',type:'CAUTION'},
  {label:'Bay of Bengal Route',x:0.52,y:0.44,r:55,color:'#00d4aa',type:'SAFE'},
  {label:'Arabian Sea Route',x:0.25,y:0.40,r:45,color:'#00d4aa',type:'SAFE'},
  {label:'Storm Cell Alpha',x:0.67,y:0.20,r:32,color:'#00b4ff',type:'STORM'},
  {label:'Storm Cell Beta',x:0.44,y:0.13,r:22,color:'#00b4ff',type:'STORM'},
  {label:'Tuna Zone',x:0.58,y:0.65,r:34,color:'#00e676',type:'BIODIV'},
  {label:'Whale Migration',x:0.33,y:0.72,r:28,color:'#00e676',type:'BIODIV'},
  {label:'Coral Hotspot',x:0.72,y:0.76,r:25,color:'#00e676',type:'BIODIV'},
];
var WAYPOINTS=[
  {label:'Chennai',x:0.21,y:0.52},
  {label:'Kochi',x:0.09,y:0.60},
  {label:'WP-1',x:0.38,y:0.47},
  {label:'WP-2',x:0.56,y:0.43},
  {label:'Andaman',x:0.80,y:0.38},
];
function buildZoneList(){
  var el=document.getElementById('zoneList');
  if(!el) return;
  var typeColors={SAFE:'var(--teal)',CAUTION:'var(--amber)',MPA:'var(--coral)',STORM:'var(--electric)',BIODIV:'var(--emerald)'};
  el.innerHTML=MAP_ZONES.map(function(z){
    return '<div class="map-zone-item"><div class="mzi-dot" style="background:'+z.color+'"></div><div class="mzi-name">'+z.label+'</div><span class="mzi-type" style="background:'+z.color+'22;color:'+z.color+'">'+z.type+'</span></div>';
  }).join('');
}
function initMap(){
  var canvas=document.getElementById('mapCanvas');
  if(!canvas) return;
  if(mapAF) cancelAnimationFrame(mapAF);
  var w=canvas.parentElement.clientWidth-2;
  var h=Math.min(480,window.innerHeight-220);
  canvas.width=w; canvas.height=h;
  var ctx=canvas.getContext('2d');
  function frame(){
    mapTick++;
    // Background
    var bg=ctx.createLinearGradient(0,0,0,h);
    bg.addColorStop(0,'#040c18'); bg.addColorStop(1,'#091b30');
    ctx.fillStyle=bg; ctx.fillRect(0,0,w,h);
    // Grid
    ctx.strokeStyle='rgba(0,212,170,0.05)'; ctx.lineWidth=1;
    for(var x=0;x<w;x+=70){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();}
    for(var y=0;y<h;y+=70){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
    // Zones
    MAP_ZONES.forEach(function(zone){
      var px=zone.x*w, py=zone.y*h;
      var pulse=1+0.05*Math.sin(mapTick*0.035+zone.x*4);
      var zg=ctx.createRadialGradient(px,py,0,px,py,zone.r*pulse*1.5);
      zg.addColorStop(0,zone.color+'44'); zg.addColorStop(1,zone.color+'00');
      ctx.fillStyle=zg; ctx.beginPath(); ctx.arc(px,py,zone.r*pulse*1.5,0,Math.PI*2); ctx.fill();
      var alpha=0.15+0.08*Math.sin(mapTick*0.025+zone.y*3);
      ctx.strokeStyle=zone.color+Math.round(alpha*255).toString(16).padStart(2,'0');
      ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(px,py,zone.r*pulse,0,Math.PI*2); ctx.stroke();
      if(zone.type==='STORM'||zone.type==='MPA'){
        var ringProgress=(mapTick*1.5)%80;
        var ringAlpha=Math.max(0,0.35-0.35*ringProgress/80);
        ctx.strokeStyle=zone.color+Math.round(ringAlpha*255).toString(16).padStart(2,'0');
        ctx.lineWidth=1; ctx.beginPath(); ctx.arc(px,py,zone.r+ringProgress,0,Math.PI*2); ctx.stroke();
      }
      ctx.fillStyle=zone.color; ctx.font='bold 10px Inter,sans-serif'; ctx.textAlign='center';
      ctx.fillText(zone.label,px,py+zone.r+16);
    });
    // Route
    ctx.setLineDash([5,4]); ctx.strokeStyle='rgba(0,212,170,0.5)'; ctx.lineWidth=2;
    ctx.beginPath();
    WAYPOINTS.forEach(function(wp,i){
      var px=wp.x*w, py=wp.y*h;
      if(i===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
    });
    ctx.stroke(); ctx.setLineDash([]);
    // Animated vessel
    var total=WAYPOINTS.length-1;
    var prog=((mapTick*0.25)%(total*100))/100;
    var seg=Math.floor(prog)%total;
    var t=prog-Math.floor(prog);
    var wA=WAYPOINTS[seg],wB=WAYPOINTS[(seg+1)%WAYPOINTS.length];
    var sx=(wA.x+(wB.x-wA.x)*t)*w, sy=(wA.y+(wB.y-wA.y)*t)*h;
    var vg=ctx.createRadialGradient(sx,sy,0,sx,sy,20);
    vg.addColorStop(0,'rgba(155,107,255,0.6)'); vg.addColorStop(1,'rgba(155,107,255,0)');
    ctx.fillStyle=vg; ctx.beginPath(); ctx.arc(sx,sy,20,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#9c6bff'; ctx.beginPath(); ctx.arc(sx,sy,5,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke();
    // Waypoints
    WAYPOINTS.forEach(function(wp){
      var px=wp.x*w, py=wp.y*h;
      ctx.fillStyle='rgba(0,212,170,0.8)'; ctx.beginPath(); ctx.arc(px,py,4,0,Math.PI*2); ctx.fill();
      ctx.fillStyle='#fff'; ctx.font='11px Inter,sans-serif'; ctx.textAlign='center';
      ctx.fillText(wp.label,px,py-10);
    });
    mapAF=requestAnimationFrame(frame);
  }
  frame();
}

// ─── Toast & Utils ──────────────────────────────────────────────────────────────
function toast(msg, type){
  var wrap=document.getElementById('toast-wrap');
  var t=document.createElement('div');
  var icons={success:'✅',warn:'⚠️',info:'💡',error:'❌'};
  t.className='toast '+(type||'info');
  t.innerHTML='<span>'+(icons[type]||'💡')+'</span><span>'+msg+'</span>';
  wrap.appendChild(t);
  setTimeout(function(){t.classList.add('show');},10);
  setTimeout(function(){t.classList.remove('show');setTimeout(function(){t.remove();},400);},4000);
}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function nowTime(){return new Date().toLocaleTimeString('en-IN',{hour12:false,timeZone:'Asia/Kolkata',hour:'2-digit',minute:'2-digit',second:'2-digit'});}

// ─── Simulate live metric flicker ──────────────────────────────────────────────
setInterval(function(){
  var r=function(a,b){return (a+Math.random()*(b-a)).toFixed(1);}
  var el;
  el=document.getElementById('m-sst'); if(el) el.textContent=r(28.0,29.2)+'°C';
  el=document.getElementById('m-wave'); if(el) el.textContent=r(1.8,3.2)+'m';
  el=document.getElementById('m-wind'); if(el) el.textContent=Math.round(14+Math.random()*14)+' kn';
}, 5000);

// ─── Mode ──────────────────────────────────────────────────────────────────────
function setMode(mode){
  chatMode=mode;
  document.getElementById('btnResearch').classList.toggle('active',mode==='research');
  document.getElementById('btnFisher').classList.toggle('active',mode==='fisher');
  buildChatSuggestions();
}
function buildChatSuggestions(){
  var el=document.getElementById('chatSugs');
  var sugs=chatMode==='fisher'
    ? ['🎣 Is it safe to go fishing today?','🌊 How high are the waves?','🐟 Where are the fish today?','⛈️ Any storms coming my way?']
    : ['Analyze the current SST anomaly in the Indian Ocean','Provide biodiversity assessment for Lakshadweep','What storm dynamics affect the Bay of Bengal?','Comprehensive route analysis: Chennai to Andaman'];
  el.innerHTML=sugs.map(function(s){return '<button class="sug-btn" onclick="sendSug(\''+s.replace(/'/g,"\\'")+'\')" >'+s+'</button>';}).join('');
}

