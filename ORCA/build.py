"""
Generate updated unified index.html with:
- Socket.IO CDN included
- API Key Config Modal
- Real-time 3D dashboard & multi-agent orchestration UI
"""

html_head = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>ORCA AI — Marine Intelligence Command</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700;900&family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap"/>
<script src="https://cdn.socket.io/4.7.5/socket.io.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
:root{
  --bg:#020810;--bg1:#040f1e;--bg2:#071528;--bg3:#0a1c38;
  --c:#00ffdd;--c2:#00ccb4;--cg:rgba(0,255,221,.1);--cg2:rgba(0,255,221,.05);
  --blue:#0088ff;--blueg:rgba(0,136,255,.1);
  --grn:#00ff88;--grng:rgba(0,255,136,.1);
  --amb:#ffaa00;--ambg:rgba(255,170,0,.1);
  --red:#ff3355;--redg:rgba(255,51,85,.1);
  --purp:#aa55ff;--purpg:rgba(170,85,255,.1);
  --txt:#c8e8f5;--ts:#5a8aaa;--tm:#2a4a6a;
  --bdr:rgba(0,255,221,.12);--bdr2:rgba(0,255,221,.25);
  --sh:0 8px 40px rgba(0,0,0,.7);
  --r:8px;--r2:14px;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;overflow:hidden}
body{
  font-family:'Space Grotesk',sans-serif;
  background:var(--bg);color:var(--txt);
  background-image:
    radial-gradient(ellipse 120% 80% at 50% -20%,rgba(0,80,180,.2) 0%,transparent 60%),
    radial-gradient(ellipse 60% 50% at 100% 100%,rgba(0,255,221,.05) 0%,transparent 50%);
}
::-webkit-scrollbar{width:3px;height:3px}
::-webkit-scrollbar-thumb{background:var(--c2);border-radius:3px}
::-webkit-scrollbar-track{background:transparent}

body::after{
  content:'';position:fixed;inset:0;pointer-events:none;z-index:9999;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,0,0,.03) 2px,rgba(0,0,0,.03) 4px);
}

#grid-bg{
  position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image:
    linear-gradient(rgba(0,255,221,.03) 1px,transparent 1px),
    linear-gradient(90deg,rgba(0,255,221,.03) 1px,transparent 1px);
  background-size:60px 60px;
}
#particles{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.pt{position:absolute;border-radius:50%;animation:ptFloat linear infinite;opacity:0}
@keyframes ptFloat{0%{opacity:0;transform:translateY(100vh)}10%{opacity:.5}90%{opacity:.2}100%{opacity:0;transform:translateY(-5vh)}}

#wave-bg{position:fixed;bottom:0;left:0;right:0;height:120px;z-index:0;pointer-events:none;overflow:hidden}
.wave{position:absolute;bottom:0;left:-100%;width:300%;height:100%;opacity:.06;animation:waveMove 8s linear infinite}
.wave svg{width:100%;height:100%}
.wave:nth-child(2){animation-delay:-4s;opacity:.04;animation-duration:12s}
@keyframes waveMove{0%{transform:translateX(0)}100%{transform:translateX(33%)}}

#app{display:flex;height:100vh;width:100vw;position:relative;z-index:1}

#sidebar{
  width:64px;min-width:64px;background:rgba(2,8,16,.96);
  border-right:1px solid var(--bdr);
  display:flex;flex-direction:column;align-items:center;
  padding:14px 0 16px;z-index:100;
  box-shadow:4px 0 30px rgba(0,0,0,.5);
}
.sb-logo{
  width:40px;height:40px;border-radius:10px;margin-bottom:18px;
  background:linear-gradient(135deg,var(--c),var(--blue));
  display:flex;align-items:center;justify-content:center;
  font-family:'Orbitron',monospace;font-size:14px;font-weight:900;color:#000;
  box-shadow:0 0 20px rgba(0,255,221,.4),0 0 50px rgba(0,255,221,.15);
  animation:logoPulse 3s ease-in-out infinite;
}
@keyframes logoPulse{0%,100%{box-shadow:0 0 20px rgba(0,255,221,.4),0 0 50px rgba(0,255,221,.15)}
50%{box-shadow:0 0 30px rgba(0,255,221,.6),0 0 80px rgba(0,255,221,.25)}}
.sb-btn{
  width:46px;height:46px;border-radius:var(--r);margin:2px 0;
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;
  color:var(--tm);font-size:18px;cursor:pointer;border:1px solid transparent;
  background:none;transition:all .2s;position:relative;
}
.sb-btn:hover{color:var(--c);background:var(--cg2);border-color:var(--bdr);transform:translateX(2px)}
.sb-btn.on{color:var(--c);background:var(--cg);border-color:var(--c);
  box-shadow:0 0 16px var(--cg),3px 0 16px rgba(0,255,221,.2)}
.sb-lbl{font-size:7px;font-weight:700;letter-spacing:.5px;text-transform:uppercase}
.sb-tip{
  position:absolute;left:54px;background:rgba(2,8,16,.98);border:1px solid var(--c);
  color:var(--c);font-size:10px;font-weight:600;padding:4px 10px;border-radius:6px;
  white-space:nowrap;opacity:0;pointer-events:none;transition:opacity .2s;z-index:999;
}
.sb-btn:hover .sb-tip{opacity:1}
.sb-div{width:32px;height:1px;background:var(--bdr);margin:6px 0}
.sb-status{margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:6px}
.orb{width:8px;height:8px;border-radius:50%;background:var(--grn);
  box-shadow:0 0 10px var(--grn);animation:pulse 2s ease-in-out infinite}
@keyframes pulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.5);opacity:.6}}

#main{flex:1;display:flex;flex-direction:column;overflow:hidden;min-width:0}

#hdr{
  height:52px;min-height:52px;background:rgba(2,8,16,.92);
  border-bottom:1px solid var(--bdr);backdrop-filter:blur(20px);
  display:flex;align-items:center;padding:0 18px;gap:12px;z-index:50;
  box-shadow:0 2px 30px rgba(0,0,0,.5);
}
.hdr-logo{
  font-family:'Orbitron',monospace;font-size:15px;font-weight:900;letter-spacing:2px;
  background:linear-gradient(90deg,var(--c),var(--blue));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
  flex-shrink:0;
}
.hdr-sub{font-size:8px;color:var(--ts);letter-spacing:1.5px;text-transform:uppercase;margin-top:1px}
.hdr-sep{width:1px;height:24px;background:var(--bdr);flex-shrink:0}
.hdr-tabs{display:flex;gap:2px;flex:1;overflow:hidden}
.h-tab{
  padding:6px 14px;border-radius:20px;font-size:11px;font-weight:600;letter-spacing:.3px;
  border:1px solid transparent;color:var(--ts);background:none;cursor:pointer;
  white-space:nowrap;transition:all .2s;flex-shrink:0;
}
.h-tab:hover{color:var(--txt);background:rgba(255,255,255,.03);border-color:var(--bdr)}
.h-tab.on{background:var(--cg);color:var(--c);border-color:var(--c);
  box-shadow:0 0 16px var(--cg)}
.hdr-right{display:flex;align-items:center;gap:10px;margin-left:auto;flex-shrink:0}
#clk{font-family:'JetBrains Mono',monospace;font-size:10px;color:var(--ts)}
.conn-pill{display:flex;align-items:center;gap:5px;padding:4px 10px;border-radius:20px;
  border:1px solid var(--bdr);background:rgba(2,8,16,.8);font-size:10px;font-weight:600}
.conn-dot{width:6px;height:6px;border-radius:50%;transition:all .3s}
.conn-dot.on{background:var(--grn);box-shadow:0 0 8px var(--grn);animation:pulse 2s infinite}
.conn-dot.off{background:var(--amb)}
#rfBtn, #keyModalBtn{padding:5px 11px;border-radius:var(--r);font-size:10px;font-weight:700;
  background:var(--cg2);border:1px solid var(--bdr);color:var(--c);cursor:pointer;
  transition:all .2s;letter-spacing:.5px;font-family:'Orbitron',monospace}
#rfBtn:hover, #keyModalBtn:hover{background:var(--cg);border-color:var(--c)}

.pane{display:none;flex:1;overflow-y:auto;padding:16px;gap:14px;flex-direction:column}
.pane.on{display:flex}

.gcard{
  background:rgba(4,15,30,.85);border:1px solid var(--bdr);border-radius:var(--r2);
  backdrop-filter:blur(16px);box-shadow:var(--sh),inset 0 1px 0 rgba(255,255,255,.04);
  overflow:hidden;transition:all .3s;
}
.gcard:hover{border-color:var(--bdr2);
  box-shadow:var(--sh),0 0 40px rgba(0,255,221,.06),inset 0 1px 0 rgba(255,255,255,.06)}
.gh{
  display:flex;align-items:center;gap:8px;padding:11px 16px;
  border-bottom:1px solid rgba(0,255,221,.06);font-size:12px;font-weight:700;
  background:linear-gradient(180deg,rgba(0,255,221,.04) 0%,transparent 100%);
  font-family:'Orbitron',monospace;letter-spacing:.5px;color:var(--c);
}
.gh-ico{font-size:14px}
.gh-action{margin-left:auto;font-size:9px;font-weight:700;color:var(--ts);
  background:none;border:none;cursor:pointer;padding:3px 8px;border-radius:5px;
  transition:all .2s;letter-spacing:.5px;text-transform:uppercase}
.gh-action:hover{color:var(--c);background:var(--cg2)}
.gb{padding:14px 16px}

.g2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.g3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.g31{display:grid;grid-template-columns:3fr 1fr;gap:14px}

.stat-card{
  background:rgba(4,15,30,.9);border:1px solid var(--bdr);border-radius:var(--r2);
  padding:14px 16px;display:flex;align-items:center;gap:12px;
  position:relative;overflow:hidden;cursor:default;transition:all .3s;
  box-shadow:var(--sh);
}
.stat-card::before{content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,rgba(255,255,255,.02) 0%,transparent 60%);pointer-events:none}
.stat-card:hover{transform:translateY(-3px);border-color:var(--bdr2)}
.stat-ico{font-size:26px}
.stat-val{font-size:26px;font-weight:700;font-family:'Orbitron',monospace;line-height:1}
.stat-lbl{font-size:9px;color:var(--ts);margin-top:3px;text-transform:uppercase;letter-spacing:.8px}
.stat-glow{position:absolute;right:-15px;bottom:-15px;width:70px;height:70px;border-radius:50%;opacity:.15;filter:blur(12px)}

.agent-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:8px}
.agent-pill{
  background:rgba(4,15,30,.9);border:1px solid var(--bdr);border-radius:var(--r2);
  padding:10px 8px;display:flex;flex-direction:column;align-items:center;gap:5px;
  cursor:pointer;transition:all .3s;position:relative;overflow:hidden;
}
.agent-pill::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,var(--c),transparent);opacity:0;transition:opacity .3s}
.agent-pill:hover{border-color:var(--c);transform:translateY(-4px);
  box-shadow:0 12px 40px rgba(0,0,0,.5),0 0 20px var(--cg)}
.agent-pill:hover::before{opacity:1}
.agent-pill.active{border-color:var(--c);background:var(--cg);
  box-shadow:0 0 20px var(--cg),0 0 40px rgba(0,255,221,.08)}
.ap-ico{font-size:22px}
.ap-name{font-size:8px;font-weight:700;color:var(--ts);text-align:center;
  text-transform:uppercase;letter-spacing:.3px;line-height:1.3}
.ap-bar{width:100%;height:3px;background:rgba(255,255,255,.05);border-radius:2px;overflow:hidden}
.ap-fill{height:100%;border-radius:2px;background:linear-gradient(90deg,var(--c),var(--blue));
  transition:width 1.5s ease}
.ap-pct{font-size:9px;font-family:'JetBrains Mono',monospace;color:var(--c)}
.ap-live{width:5px;height:5px;border-radius:50%;background:var(--grn);
  box-shadow:0 0 6px var(--grn);animation:pulse 2s infinite;position:absolute;top:6px;right:6px}

.metric-tile{
  background:rgba(0,255,221,.04);border:1px solid var(--bdr);border-radius:var(--r);
  padding:10px 12px;transition:all .2s;
}
.metric-tile:hover{background:rgba(0,255,221,.07);border-color:var(--bdr2);transform:scale(1.02)}
.mt-l{font-size:8px;color:var(--tm);text-transform:uppercase;letter-spacing:.8px;font-weight:700}
.mt-v{font-size:20px;font-weight:700;font-family:'Orbitron',monospace;line-height:1.1}
.mt-s{font-size:9px;margin-top:2px;display:flex;align-items:center;gap:2px}
.up{color:var(--grn)}.dn{color:var(--red)}.nu{color:var(--amb)}

.feed{display:flex;flex-direction:column;overflow-y:auto;max-height:300px}
.feed-item{display:flex;align-items:flex-start;gap:7px;padding:8px 14px;
  border-bottom:1px solid rgba(255,255,255,.02);animation:fdIn .3s ease}
.feed-item:hover{background:rgba(0,255,221,.02)}
@keyframes fdIn{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:translateX(0)}}
.fd-ico{font-size:13px;flex-shrink:0;margin-top:1px}
.fd-body{flex:1;min-width:0}
.fd-agent{font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:1px}
.fd-msg{font-size:10px;color:var(--ts);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fd-time{font-size:8px;color:var(--tm);font-family:'JetBrains Mono',monospace;flex-shrink:0}

.alert-bar{display:flex;align-items:flex-start;gap:10px;padding:10px 13px;
  border-radius:var(--r);border-left:3px solid;font-size:11px;animation:fdIn .4s ease}
.alert-bar.warn{background:rgba(255,170,0,.07);border-left-color:var(--amb);color:var(--amb)}
.alert-bar.danger{background:rgba(255,51,85,.07);border-left-color:var(--red);color:var(--red)}
.alert-bar.info{background:rgba(0,255,221,.07);border-left-color:var(--c);color:var(--c)}
.ab-ico{font-size:15px;flex-shrink:0}
.ab-title{font-weight:700;font-size:11px}
.ab-sub{font-size:10px;opacity:.8;margin-top:2px;color:var(--ts)}

.prog-row{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,.02);font-size:10px}
.pr-lbl{width:160px;flex-shrink:0;display:flex;align-items:center;gap:6px;color:var(--ts)}
.pr-bar{flex:1;height:5px;background:rgba(255,255,255,.05);border-radius:3px;overflow:hidden}
.pr-fill{height:100%;border-radius:3px;background:linear-gradient(90deg,var(--c),var(--blue));transition:width 1.5s ease}
.pr-val{width:36px;text-align:right;font-family:'JetBrains Mono',monospace;font-size:10px;color:var(--c)}

.chart-wrap{position:relative;min-height:200px}

.live-badge{
  padding:2px 8px;border-radius:20px;font-size:8px;font-weight:700;
  background:var(--grng);color:var(--grn);border:1px solid rgba(0,255,136,.25);
  display:flex;align-items:center;gap:4px;animation:liveBadge 2s infinite;
  font-family:'Orbitron',monospace;letter-spacing:.5px;
}
.live-badge::before{content:'';width:5px;height:5px;border-radius:50%;
  background:var(--grn);box-shadow:0 0 6px var(--grn);animation:pulse 1.5s infinite}
@keyframes liveBadge{0%,100%{box-shadow:0 0 8px rgba(0,255,136,.2)}50%{box-shadow:0 0 16px rgba(0,255,136,.4)}}

.adc{
  background:rgba(4,15,30,.9);border:1px solid var(--bdr);border-radius:var(--r2);
  overflow:hidden;transition:all .3s;box-shadow:var(--sh);
}
.adc:hover{border-color:var(--bdr2);transform:translateY(-4px);
  box-shadow:var(--sh),0 20px 50px rgba(0,0,0,.4),0 0 30px rgba(0,255,221,.06)}
.adc-top{padding:14px 16px;display:flex;align-items:flex-start;gap:10px;
  background:linear-gradient(135deg,rgba(0,255,221,.05) 0%,transparent 70%);
  border-bottom:1px solid rgba(0,255,221,.06)}
.adc-ico{font-size:30px}
.adc-info h3{font-size:12px;font-weight:700;font-family:'Orbitron',monospace;letter-spacing:.5px}
.adc-key{font-size:9px;color:var(--tm);font-family:'JetBrains Mono',monospace;margin-top:2px}
.adc-body{padding:12px 16px}
.adc-desc{font-size:11px;color:var(--ts);line-height:1.6;margin-bottom:10px}
.btn-qa{width:100%;padding:8px;border-radius:var(--r);font-size:10px;font-weight:700;
  background:var(--cg);border:1px solid rgba(0,255,221,.2);color:var(--c);cursor:pointer;
  transition:all .2s;text-transform:uppercase;letter-spacing:.8px;font-family:'Orbitron',monospace}
.btn-qa:hover{background:var(--c);color:#000;box-shadow:0 0 20px var(--cg)}

#pane-chat{flex-direction:row!important;padding:0!important;gap:0!important;
  height:calc(100vh - 52px)!important;overflow:hidden!important}
.chat-left{flex:1;display:flex;flex-direction:column;overflow:hidden;border-right:1px solid var(--bdr)}
.chat-right{width:270px;display:flex;flex-direction:column;overflow:hidden;background:rgba(2,8,16,.7)}

.ctop{display:flex;align-items:center;gap:10px;padding:12px 16px;
  border-bottom:1px solid var(--bdr);background:rgba(2,8,16,.9);flex-shrink:0;
  backdrop-filter:blur(20px)}
.cav{
  width:38px;height:38px;border-radius:10px;flex-shrink:0;
  background:linear-gradient(135deg,var(--c),var(--blue));
  display:flex;align-items:center;justify-content:center;
  font-family:'Orbitron',monospace;font-size:12px;font-weight:900;color:#000;
  box-shadow:0 0 16px rgba(0,255,221,.4);animation:logoPulse 3s ease-in-out infinite;
}
.ctop h3{font-size:13px;font-weight:700;font-family:'Orbitron',monospace;letter-spacing:.3px}
.ctop p{font-size:9px;color:var(--tm);margin-top:1px}
.mode-btns{display:flex;gap:4px;margin-left:auto}
.mdb{padding:4px 11px;border-radius:20px;font-size:9px;font-weight:700;cursor:pointer;
  border:1px solid var(--bdr);background:none;color:var(--ts);transition:all .2s;
  text-transform:uppercase;letter-spacing:.5px;font-family:'Orbitron',monospace}
.mdb.on{background:var(--cg);border-color:var(--c);color:var(--c)}
.mdb:hover{border-color:var(--c);color:var(--c)}

.msgs{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:12px}
.msg{display:flex;gap:9px;animation:bubIn .3s ease}
.msg.usr{flex-direction:row-reverse}
@keyframes bubIn{from{opacity:0;transform:translateY(10px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}
.mav{width:30px;height:30px;border-radius:8px;flex-shrink:0;
  background:linear-gradient(135deg,var(--c),var(--blue));
  display:flex;align-items:center;justify-content:center;
  font-size:10px;font-weight:900;color:#000;box-shadow:0 0 12px rgba(0,255,221,.3);
  font-family:'Orbitron',monospace}
.msg.usr .mav{background:linear-gradient(135deg,var(--purp),var(--blue));color:#fff}
.mbody{display:flex;flex-direction:column;gap:3px;max-width:75%}
.msg.usr .mbody{align-items:flex-end}
.mname{font-size:9px;font-weight:700;color:var(--c);font-family:'Orbitron',monospace;letter-spacing:.3px}
.mnote{color:var(--tm);font-weight:400;margin-left:6px;font-family:'Space Grotesk',sans-serif}
.mbub{
  background:rgba(4,15,30,.95);border:1px solid var(--bdr);border-radius:12px;
  padding:10px 14px;font-size:12px;line-height:1.65;
  box-shadow:0 4px 20px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.03);
}
.mbub:hover{border-color:var(--bdr2)}
.msg.usr .mbub{background:rgba(0,255,221,.07);border-color:rgba(0,255,221,.2)}
.mtime{font-size:8px;color:var(--tm);font-family:'JetBrains Mono',monospace}
.atags{display:flex;flex-wrap:wrap;gap:4px;margin-top:7px}
.atag{font-size:8px;padding:2px 7px;border-radius:20px;background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.07);color:var(--ts)}

.fisher-box{
  background:linear-gradient(135deg,rgba(0,255,221,.1),rgba(0,136,255,.07));
  border:2px solid var(--c);border-radius:var(--r);padding:12px;margin-bottom:9px;
}
.fb-label{font-size:8px;font-weight:700;color:var(--c);text-transform:uppercase;
  letter-spacing:1.5px;margin-bottom:6px;font-family:'Orbitron',monospace}
.fb-text{font-size:14px;font-weight:600;color:var(--txt);line-height:1.6}

.md h1,.md h2,.md h3{font-size:12px;font-weight:700;color:var(--c);margin:8px 0 4px;
  font-family:'Orbitron',monospace;letter-spacing:.3px}
.md p{margin:4px 0;font-size:12px}
.md ul,.md ol{margin:4px 0 4px 16px}
.md li{margin:2px 0;font-size:12px}
.md strong{color:var(--txt);font-weight:700}
.md code{background:rgba(0,255,221,.08);padding:1px 5px;border-radius:4px;
  font-family:'JetBrains Mono',monospace;font-size:10px;color:var(--c)}

.typing-row{display:none;align-items:center;gap:10px;padding:8px 16px;
  font-size:10px;color:var(--tm);border-top:1px solid rgba(255,255,255,.03);flex-shrink:0}
.typing-row.on{display:flex}
.tdots span{width:5px;height:5px;border-radius:50%;background:var(--c);
  display:inline-block;animation:td 1.2s ease-in-out infinite;margin:0 1px}
.tdots span:nth-child(2){animation-delay:.2s}
.tdots span:nth-child(3){animation-delay:.4s}
@keyframes td{0%,80%,100%{transform:scale(.4);opacity:.3}40%{transform:scale(1);opacity:1}}

.cinput-zone{padding:10px 14px;border-top:1px solid var(--bdr);background:rgba(2,8,16,.8);flex-shrink:0}
.csugs{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:8px}
.sug{padding:5px 11px;border-radius:20px;font-size:10px;font-weight:500;border:1px solid var(--bdr);
  background:rgba(0,255,221,.03);color:var(--ts);cursor:pointer;transition:all .2s}
.sug:hover{border-color:var(--c);color:var(--c);background:var(--cg);transform:translateY(-1px)}
.crow{display:flex;gap:8px}
#minput{
  flex:1;background:rgba(255,255,255,.04);border:1px solid var(--bdr);border-radius:10px;
  color:var(--txt);font-size:12px;padding:10px 14px;resize:none;outline:none;
  min-height:44px;max-height:120px;transition:all .2s;font-family:'Space Grotesk',sans-serif;
}
#minput:focus{border-color:var(--c);box-shadow:0 0 16px rgba(0,255,221,.1)}
#minput::placeholder{color:var(--tm)}
#sendbtn{
  width:44px;height:44px;border-radius:10px;flex-shrink:0;
  background:linear-gradient(135deg,var(--c),var(--blue));
  color:#000;font-size:17px;display:flex;align-items:center;justify-content:center;
  cursor:pointer;border:none;transition:all .2s;box-shadow:0 0 16px rgba(0,255,221,.2);
}
#sendbtn:hover{box-shadow:0 0 24px rgba(0,255,221,.4),0 4px 16px rgba(0,0,0,.3);transform:scale(1.07)}
#sendbtn:disabled{opacity:.25;cursor:not-allowed;transform:none}

.cr-sec{flex:1;overflow-y:auto;padding:12px 10px;border-bottom:1px solid var(--bdr)}
.cr-sec:last-child{border-bottom:none}
.cr-title{font-size:8px;font-weight:700;color:var(--tm);text-transform:uppercase;
  letter-spacing:1.2px;margin-bottom:8px;font-family:'Orbitron',monospace}
.cr-ai{display:flex;align-items:center;gap:7px;padding:6px 8px;border-radius:var(--r);
  background:rgba(0,255,221,.03);border:1px solid rgba(0,255,221,.06);margin-bottom:4px;transition:all .2s}
.cr-ai:hover{background:var(--cg);border-color:var(--bdr2);transform:translateX(2px)}
.cr-ico{font-size:15px}
.cr-nm{font-size:10px;font-weight:600;color:var(--ts)}
.cr-st{font-size:8px;color:var(--tm);font-family:'JetBrains Mono',monospace}
.cr-dot{width:5px;height:5px;border-radius:50%;background:var(--grn);
  box-shadow:0 0 6px var(--grn);margin-left:auto;animation:pulse 2s infinite}

#mapCanvas{display:block;width:100%}
.map-legend{display:flex;flex-wrap:wrap;gap:9px;padding:8px 14px;border-top:1px solid var(--bdr)}
.leg{display:flex;align-items:center;gap:5px;font-size:9px;color:var(--ts)}
.legdot{width:8px;height:8px;border-radius:50%;flex-shrink:0}

.zli{display:flex;align-items:center;gap:8px;padding:7px 12px;border-bottom:1px solid rgba(255,255,255,.02);font-size:10px;transition:background .2s}
.zli:hover{background:rgba(0,255,221,.02)}
.zli-dot{width:7px;height:7px;border-radius:50%;flex-shrink:0}
.zli-name{flex:1;color:var(--ts)}
.zli-type{font-size:8px;font-weight:700;padding:2px 7px;border-radius:20px;
  text-transform:uppercase;letter-spacing:.5px;font-family:'Orbitron',monospace}

#toasts{position:fixed;bottom:18px;right:18px;z-index:9999;display:flex;flex-direction:column;gap:7px}
.toast{display:flex;align-items:center;gap:8px;padding:10px 14px;min-width:220px;
  border-radius:10px;background:rgba(4,15,30,.97);border:1px solid var(--bdr);
  font-size:11px;transform:translateX(140%);transition:transform .3s ease;
  box-shadow:var(--sh);backdrop-filter:blur(20px)}
.toast.show{transform:translateX(0)}
.toast.success{border-color:var(--grn)}
.toast.warn{border-color:var(--amb)}
.toast.error{border-color:var(--red)}

/* Modal */
.modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.8);backdrop-filter:blur(10px);z-index:10000;display:none;align-items:center;justify-content:center}
.modal-overlay.show{display:flex}
.modal-box{background:var(--bg2);border:1px solid var(--c);border-radius:var(--r2);padding:24px;width:90%;max-width:440px;box-shadow:0 0 50px rgba(0,255,221,.2)}
.modal-hdr{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;font-family:'Orbitron',monospace;font-size:14px;color:var(--c)}
.modal-inp{width:100%;padding:10px 12px;background:rgba(255,255,255,.05);border:1px solid var(--bdr);border-radius:var(--r);color:var(--txt);font-family:'JetBrains Mono',monospace;font-size:12px;outline:none;margin-bottom:14px}
.modal-inp:focus{border-color:var(--c)}
.modal-btn{padding:10px 18px;background:linear-gradient(135deg,var(--c),var(--blue));border:none;border-radius:var(--r);color:#000;font-weight:700;cursor:pointer;font-family:'Orbitron',monospace;font-size:11px}
</style>
</head>
<body>
<div id="grid-bg"></div>
<div id="particles"></div>
<div id="wave-bg">
<div class="wave"><svg viewBox="0 0 1200 120" preserveAspectRatio="none"><path d="M0,60 C200,100 400,20 600,60 C800,100 1000,20 1200,60 L1200,120 L0,120 Z" fill="rgba(0,255,221,1)"/></svg></div>
<div class="wave"><svg viewBox="0 0 1200 120" preserveAspectRatio="none"><path d="M0,40 C150,80 350,10 600,50 C850,90 1050,15 1200,45 L1200,120 L0,120 Z" fill="rgba(0,136,255,1)"/></svg></div>
</div>

<div id="app">
<nav id="sidebar">
  <div class="sb-logo">ORC</div>
  <button class="sb-btn on" data-tab="overview"><span>⬡</span><span class="sb-lbl">Home</span><span class="sb-tip">Overview</span></button>
  <button class="sb-btn" data-tab="agents"><span>🤖</span><span class="sb-lbl">Agents</span><span class="sb-tip">All 7 Agents</span></button>
  <button class="sb-btn" data-tab="chat"><span>◎</span><span class="sb-lbl">Chat</span><span class="sb-tip">Ask ORCA</span></button>
  <button class="sb-btn" data-tab="live"><span>◈</span><span class="sb-lbl">Live</span><span class="sb-tip">Live Status</span></button>
  <button class="sb-btn" data-tab="graphs"><span>▦</span><span class="sb-lbl">Data</span><span class="sb-tip">Analytics</span></button>
  <button class="sb-btn" data-tab="map"><span>◉</span><span class="sb-lbl">Map</span><span class="sb-tip">Ocean Map</span></button>
  <div class="sb-div"></div>
  <div class="sb-status"><div class="orb" title="System Live"></div></div>
</nav>
<div id="main">
<header id="hdr">
  <div><div class="hdr-logo">ORCA AI</div><div class="hdr-sub">Ocean Research &amp; Collaborative Agent Network</div></div>
  <div class="hdr-sep"></div>
  <div class="hdr-tabs" id="hdrTabs">
    <button class="h-tab on" data-tab="overview">⬡ Overview</button>
    <button class="h-tab" data-tab="agents">🤖 Agents</button>
    <button class="h-tab" data-tab="chat">◎ Intelligence Chat</button>
    <button class="h-tab" data-tab="live">◈ Live Status</button>
    <button class="h-tab" data-tab="graphs">▦ Analytics</button>
    <button class="h-tab" data-tab="map">◉ Ocean Map</button>
  </div>
  <div class="hdr-right">
    <button id="keyModalBtn" title="Set Gemini API Key">🔑 API KEY</button>
    <div id="clk">--:--:--</div>
    <div class="conn-pill"><div class="conn-dot on" id="cdot"></div><span id="ctxt">Live Backend</span></div>
    <button id="rfBtn" title="Refresh">REFRESH</button>
  </div>
</header>

<!-- OVERVIEW PANE -->
<div class="pane on" id="pane-overview">
  <div id="alertRow" style="display:flex;flex-direction:column;gap:8px">
    <div class="alert-bar warn"><span class="ab-ico">⚠</span><div><div class="ab-title">CYCLONE WATCH — BAY OF BENGAL</div><div class="ab-sub">Tropical system 320nm SE of Chennai. Cat-1 equivalent developing. Monitor over next 48h.</div></div></div>
    <div class="alert-bar info"><span class="ab-ico">◈</span><div><div class="ab-title">SST ANOMALY: +1.4°C — CORAL BLEACHING WATCH ACTIVE</div><div class="ab-sub">Lakshadweep: 6.2 Degree Heating Weeks (threshold: 4). Intervention window 8-12 days.</div></div></div>
  </div>
  <div class="g4">
    <div class="stat-card"><span class="stat-ico">🤖</span><div><div class="stat-val" style="color:var(--c)" id="st-ag">7</div><div class="stat-lbl">Active Agents</div></div><div class="stat-glow" style="background:var(--c)"></div></div>
    <div class="stat-card"><span class="stat-ico">✦</span><div><div class="stat-val" style="color:var(--grn)" id="st-dn">128</div><div class="stat-lbl">Tasks Completed</div></div><div class="stat-glow" style="background:var(--grn)"></div></div>
    <div class="stat-card"><span class="stat-ico">⚙</span><div><div class="stat-val" style="color:var(--blue)" id="st-pr">7</div><div class="stat-lbl">In Progress</div></div><div class="stat-glow" style="background:var(--blue)"></div></div>
    <div class="stat-card"><span class="stat-ico">◎</span><div><div class="stat-val" style="color:var(--amb)" id="st-ri">4.2</div><div class="stat-lbl">Risk Index</div></div><div class="stat-glow" style="background:var(--amb)"></div></div>
  </div>
  <div class="gcard">
    <div class="gh"><span class="gh-ico">🤖</span> AGENT NETWORK — 7 UNIFIED SPECIALISTS
      <div class="live-badge" style="margin-left:auto">LIVE</div>
    </div>
    <div class="gb"><div class="agent-grid" id="agentNet"></div></div>
  </div>
  <div class="g3">
    <div class="gcard">
      <div class="gh"><span class="gh-ico">◈</span> OCEAN METRICS — REAL TIME</div>
      <div class="gb"><div class="g2" style="gap:8px">
        <div class="metric-tile"><div class="mt-l">Sea Surface Temp</div><div class="mt-v" style="color:var(--blue)" id="m-sst">28.4°C</div><div class="mt-s up">▲ +1.2°C anomaly</div></div>
        <div class="metric-tile"><div class="mt-l">Wave Height</div><div class="mt-v" style="color:var(--c)" id="m-wave">2.1m</div><div class="mt-s nu">→ Moderate</div></div>
        <div class="metric-tile"><div class="mt-l">Wind Speed</div><div class="mt-v" style="color:var(--amb)" id="m-wind">18 kn</div><div class="mt-s nu">NNE Direction</div></div>
        <div class="metric-tile"><div class="mt-l">Visibility</div><div class="mt-v" style="color:var(--grn)" id="m-vis">12 km</div><div class="mt-s up">▲ Clear</div></div>
        <div class="metric-tile"><div class="mt-l">Risk Index</div><div class="mt-v" style="color:var(--amb)" id="m-risk">4.2/10</div><div class="mt-s nu">→ Moderate</div></div>
        <div class="metric-tile"><div class="mt-l">Biodiversity</div><div class="mt-v" style="color:var(--grn)" id="m-bio">7.4/10</div><div class="mt-s up">▲ HIGH</div></div>
      </div></div>
    </div>
    <div class="gcard">
      <div class="gh"><span class="gh-ico">◌</span> SST 24H TREND</div>
      <div class="gb chart-wrap" style="height:200px"><canvas id="miniChart"></canvas></div>
    </div>
    <div class="gcard">
      <div class="gh"><span class="gh-ico">◈</span> LIVE AGENT ACTIVITY
        <button class="gh-action" data-tab="live">All →</button>
      </div>
      <div class="feed" id="dashFeed"></div>
    </div>
  </div>
  <div class="gcard">
    <div class="gh"><span class="gh-ico">◎</span> QUICK INTELLIGENCE QUERIES — ALL 7 AGENTS RESPOND</div>
    <div class="gb" style="display:flex;flex-wrap:wrap;gap:7px">
      <button class="sug" data-query="Is it safe to fish today near Chennai coast?">🎣 Safe to fish today?</button>
      <button class="sug" data-query="Are there storms forming in Bay of Bengal?">⛈ Storm alerts?</button>
      <button class="sug" data-query="What is the current sea surface temperature and ocean conditions?">🌡 Ocean conditions</button>
      <button class="sug" data-query="Plan optimal route from Chennai to Andaman Islands">🧭 Route to Andaman</button>
      <button class="sug" data-query="What marine species are active in the Bay of Bengal right now?">🐋 Active species</button>
      <button class="sug" data-query="Are there any restricted or protected marine zones near Tamil Nadu coast?">🚫 Restricted zones</button>
      <button class="sug" data-query="Give me a full marine safety briefing for today">📋 Safety briefing</button>
      <button class="sug" data-query="What are coral reef conditions near Lakshadweep?">🪸 Coral status</button>
    </div>
  </div>
</div>

<!-- AGENTS PANE -->
<div class="pane" id="pane-agents">
  <div class="gcard">
    <div class="gh"><span class="gh-ico">🤖</span> ALL 7 MARINE INTELLIGENCE AGENTS — UNIFIED NETWORK
      <div class="live-badge" style="margin-left:auto">7 AGENTS LIVE</div>
    </div>
    <div class="gb"><div id="agentsGrid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px"></div></div>
  </div>
  <div class="gcard">
    <div class="gh"><span class="gh-ico">⚡</span> REAL-TIME PROCESSING LOAD</div>
    <div class="gb" id="agProgList"></div>
  </div>
</div>

<!-- CHAT PANE -->
<div class="pane" id="pane-chat">
  <div class="chat-left">
    <div class="ctop">
      <div class="cav">O</div>
      <div><h3>ORCA INTELLIGENCE</h3><p>All 7 specialist agents collaborate on every answer</p></div>
      <div class="mode-btns">
        <button class="mdb on" id="btnR" data-mode="research">RESEARCH</button>
        <button class="mdb" id="btnF" data-mode="fisher">FISHER</button>
      </div>
      <button id="clearBtn" style="margin-left:8px;padding:5px 10px;border-radius:6px;background:rgba(255,255,255,.04);border:1px solid var(--bdr);color:var(--ts);font-size:9px;cursor:pointer;transition:all .2s;text-transform:uppercase;letter-spacing:.8px">Clear</button>
    </div>
    <div class="msgs" id="chatMsgs">
      <div class="msg">
        <div class="mav">O</div>
        <div class="mbody">
          <div class="mname">ORCA AI <span class="mnote">All 7 agents active</span></div>
          <div class="mbub">
            <p>Welcome to <strong>ORCA Marine Intelligence Command</strong>. I coordinate <strong>7 specialist models</strong> into a single unified intelligence stream:</p>
            <div style="display:flex;flex-wrap:wrap;gap:4px;margin:9px 0">
              <span class="atag">🌤️ Weather Agent</span><span class="atag">🗺️ Geofencing Agent</span><span class="atag">⚠️ Risk &amp; Safety Agent</span><span class="atag">🧭 Route Planner Agent</span><span class="atag">🌡️ Sea Temp Agent</span><span class="atag">🐋 Biodiversity Agent</span><span class="atag">🧠 Orchestrator Agent</span>
            </div>
            <p>Switch between <strong>RESEARCH</strong> mode for deep analysis and <strong>FISHER</strong> mode for direct actionable safety and catch advice.</p>
          </div>
          <div class="mtime" id="wtime"></div>
        </div>
      </div>
    </div>
    <div class="typing-row" id="typingRow">
      <div class="tdots"><span></span><span></span><span></span></div>
      <span id="typingLbl">All 7 agents analyzing your query...</span>
    </div>
    <div class="cinput-zone">
      <div class="csugs" id="csugs"></div>
      <div class="crow">
        <textarea id="minput" rows="1" placeholder="Ask ORCA about fishing safety, routes, storm alerts, marine life, sea temp..."></textarea>
        <button id="sendbtn">➤</button>
      </div>
    </div>
  </div>
  <div class="chat-right">
    <div class="cr-sec" style="flex:0 0 auto">
      <div class="cr-title">7 Active Agents</div>
      <div id="crList"></div>
    </div>
    <div class="cr-sec" style="flex:1">
      <div class="cr-title">Last Contributions</div>
      <div id="crContrib" style="font-size:10px;color:var(--tm)">Send a message to view each agent's individual findings.</div>
    </div>
  </div>
</div>

<!-- LIVE PANE -->
<div class="pane" id="pane-live">
  <div class="g2">
    <div class="gcard">
      <div class="gh"><span class="gh-ico">⚡</span> ACTIVE ALERTS &amp; WARNINGS</div>
      <div class="gb" style="display:flex;flex-direction:column;gap:8px" id="liveAlerts">
        <div class="alert-bar danger"><span class="ab-ico">🌀</span><div><div class="ab-title">CYCLONE WATCH — BAY OF BENGAL</div><div class="ab-sub">Tropical system 320nm SE of Chennai. Cat-1 equivalent. Landfall probability 28%.</div></div></div>
        <div class="alert-bar warn"><span class="ab-ico">🌡️</span><div><div class="ab-title">SST ANOMALY — CORAL BLEACHING WATCH</div><div class="ab-sub">Lakshadweep: 6.2 DHW critical. Gulf of Mannar: 3.8 DHW warning. Intervention: 8-12 days.</div></div></div>
        <div class="alert-bar info"><span class="ab-ico">🐋</span><div><div class="ab-title">CETACEAN MIGRATION ROUTE ACTIVE</div><div class="ab-sub">3 blue whale pods tracked in Arabian Sea. Vessel speed restriction recommended.</div></div></div>
        <div class="alert-bar warn"><span class="ab-ico">🎣</span><div><div class="ab-title">FISHING ADVISORY — GULF OF MANNAR</div><div class="ab-sub">Tuna biomass -12% from last quarter. Sustainable yield models advise reduced activity.</div></div></div>
      </div>
    </div>
    <div class="gcard">
      <div class="gh"><span class="gh-ico">◈</span> LIVE AGENT STREAM
        <button class="gh-action" id="clrActBtn">Clear</button>
      </div>
      <div class="feed" id="liveFeed" style="max-height:340px"></div>
    </div>
  </div>
  <div class="gcard">
    <div class="gh"><span class="gh-ico">⚡</span> ALL 7 AGENTS — PROCESSING STATUS</div>
    <div class="gb" id="liveProgList"></div>
  </div>
</div>

<!-- GRAPHS PANE -->
<div class="pane" id="pane-graphs">
  <div class="g2">
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> SEA SURFACE TEMPERATURE — 7-DAY FORECAST</div><div class="gb chart-wrap" style="height:240px"><canvas id="sstChart"></canvas></div></div>
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> WAVE HEIGHT &amp; WIND SPEED — 24H</div><div class="gb chart-wrap" style="height:240px"><canvas id="waveChart"></canvas></div></div>
  </div>
  <div class="g2">
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> ENVIRONMENTAL RISK RADAR</div><div class="gb chart-wrap" style="height:250px"><canvas id="riskChart"></canvas></div></div>
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> MARINE BIODIVERSITY INDEX</div><div class="gb chart-wrap" style="height:250px"><canvas id="bioChart"></canvas></div></div>
  </div>
  <div class="g2">
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> AGENT CONTRIBUTION DISTRIBUTION</div><div class="gb chart-wrap" style="height:250px"><canvas id="agPie"></canvas></div></div>
    <div class="gcard"><div class="gh"><span class="gh-ico">◌</span> REGIONAL TEMPERATURE COMPARISON</div><div class="gb chart-wrap" style="height:250px"><canvas id="regChart"></canvas></div></div>
  </div>
</div>

<!-- MAP PANE -->
<div class="pane" id="pane-map">
  <div class="g31">
    <div class="gcard" style="overflow:hidden">
      <div class="gh"><span class="gh-ico">◉</span> INDIAN OCEAN INTELLIGENCE MAP
        <div class="live-badge" style="margin-left:auto">ANIMATED LIVE</div>
      </div>
      <canvas id="mapCanvas"></canvas>
      <div class="map-legend">
        <div class="leg"><div class="legdot" style="background:var(--c)"></div>Safe Route</div>
        <div class="leg"><div class="legdot" style="background:var(--amb)"></div>Caution</div>
        <div class="leg"><div class="legdot" style="background:var(--red)"></div>MPA/Restricted</div>
        <div class="leg"><div class="legdot" style="background:var(--blue)"></div>Storm Cell</div>
        <div class="leg"><div class="legdot" style="background:var(--grn)"></div>Biodiversity</div>
        <div class="leg"><div class="legdot" style="background:var(--purp)"></div>Vessel</div>
      </div>
    </div>
    <div class="gcard" style="overflow-y:auto">
      <div class="gh"><span class="gh-ico">◉</span> ACTIVE ZONES</div>
      <div id="zoneList"></div>
    </div>
  </div>
</div>

</div></div>

<!-- API KEY MODAL -->
<div class="modal-overlay" id="keyModal">
  <div class="modal-box">
    <div class="modal-hdr">
      <span>🔑 SET GEMINI API KEY</span>
      <span style="cursor:pointer" onclick="closeKeyModal()">✕</span>
    </div>
    <p style="font-size:11px;color:var(--ts);line-height:1.6;margin-bottom:12px">
      Enter your Google Gemini API Key to connect all 7 models to live Gemini 2.0 Flash generation.
      Get a free key at <a href="https://aistudio.google.com/apikey" target="_blank" style="color:var(--c);text-decoration:underline">aistudio.google.com</a>.
    </p>
    <input type="password" class="modal-inp" id="apiKeyInput" placeholder="AIzaSy..."/>
    <div style="display:flex;gap:8px;justify-content:flex-end">
      <button onclick="closeKeyModal()" style="padding:8px 14px;background:none;border:1px solid var(--bdr);color:var(--ts);border-radius:var(--r);cursor:pointer;font-size:11px">Cancel</button>
      <button class="modal-btn" onclick="saveApiKey()">SAVE &amp; CONNECT</button>
    </div>
  </div>
</div>

<div id="toasts"></div>
'''

with open(r"C:\ORCA\index.html", "w", encoding="utf-8") as f:
    f.write(html_head)

print("Updated index.html base written.")
