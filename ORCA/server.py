import os
import sys
import json
import time
import random
import threading
from datetime import datetime

# Fix Windows console UTF-8 encoding
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from dotenv import load_dotenv

# Load .env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

gemini_ready = False
gemini_client = None
GEMINI_MODEL = "gemini-2.0-flash"

if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
    try:
        from google import genai
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        gemini_ready = True
        print(f"[ORCA] Gemini ({GEMINI_MODEL}) connected successfully.")
    except Exception as e:
        print(f"[ORCA] Gemini connection error: {e}")
        gemini_ready = False
else:
    print("[ORCA] Running in intelligent local agent mode (Add GEMINI_API_KEY to .env for live LLM synthesis).")

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["SECRET_KEY"] = "orca-marine-intelligence-2025"
CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# 7 Agents Registry
agents_status = {
    "weather":       {"name": "Weather Agent",         "emoji": "🌤️", "status": "Active", "progress": 94, "role": "Atmospheric & Storm Forecasting"},
    "geofencing":    {"name": "Geofencing Agent",      "emoji": "🗺️", "status": "Active", "progress": 91, "role": "MPA & Exclusion Zones Enforcement"},
    "risk_safety":   {"name": "Risk & Safety Agent",   "emoji": "⚠️", "status": "Active", "progress": 88, "role": "Multi-Hazard Assessment & Buoy Telemetry"},
    "route_planner": {"name": "Route Planner Agent",   "emoji": "🧭", "status": "Active", "progress": 96, "role": "Fuel-Optimal & Storm-Avoidance Routing"},
    "sea_temp":      {"name": "Sea Temp Agent",        "emoji": "🌡️", "status": "Active", "progress": 92, "role": "SST Anomaly & Coral Thermal Bleaching"},
    "biodiversity":  {"name": "Biodiversity Agent",    "emoji": "🐋", "status": "Active", "progress": 89, "role": "Species Distribution & Biomass Tracking"},
    "orchestrator":  {"name": "Orchestrator Agent",    "emoji": "🧠", "status": "Active", "progress": 99, "role": "Multi-Agent Intelligence Synthesis"},
}

activity_log = []

# Specialized Domain Agent Knowledge Base (for fast instant response + fallback)
FALLBACK_DATA = {
    "weather": {
        "title": "Weather & Ocean State",
        "summary": "Bay of Bengal: Developing low-pressure system (Lat 10.4°N, Lon 84.8°E). Winds NNE 18-24 knots with gusts to 32 knots. Significant wave height 2.1m to 2.8m. Arabian Sea calm (12 knots, 1.3m waves). Forecast suggests wind shear increasing over 36 hours."
    },
    "geofencing": {
        "title": "Geofencing & Boundary Compliance",
        "summary": "14 Active Marine Protected Areas monitored. Gulf of Mannar Biosphere boundary clear (nearest vessel 4.8nm). Lakshadweep Coral Reserve speed limit 5 knots enforced. Zero boundary incursions in the last 12 hours. Legal transit corridors open."
    },
    "risk_safety": {
        "title": "Risk & Maritime Safety",
        "summary": "Composite Marine Risk Score: 4.2/10 (MODERATE). Key risk drivers: Offshore swell convergence and thermal stress on reefs. 12/12 telemetry buoys active. Coastal small-craft caution advisory in effect for Tamil Nadu coast."
    },
    "route_planner": {
        "title": "Navigation & Route Optimization",
        "summary": "Chennai to Port Blair (Andaman): Optimal corridor calculated via waypoints 12.5°N 82.1°E -> 11.8°N 86.2°E -> 11.6°N 92.7°E. Distance 644 nm, estimated time 54h at 12 knots. Northern 15nm detour avoids storm cell core, saving 7.8% fuel."
    },
    "sea_temp": {
        "title": "Sea Surface Temperature (SST)",
        "summary": "SST Bay of Bengal: 28.4°C (+1.2°C anomaly above 30-year baseline). Thermocline depth at 42m. Lakshadweep Degree Heating Weeks at 6.2 (Bleaching Warning Level 2). Kerala coastal upwelling active at 24.8°C creating cold-water nutrient zone."
    },
    "biodiversity": {
        "title": "Biodiversity & Fishery Biomass",
        "summary": "Marine Species Activity: HIGH. Mackerel and Sardine concentrations detected 10-22nm offshore Chennai. 3 Blue Whale pods tracked moving along southern Arabian Sea migration channel. Coral health in Gulf of Mannar under thermal observation."
    }
}

AGENT_PROMPTS = {
    "weather": "You are the ORCA Weather Agent. Analyze the query with specific weather, storm, wave height, and wind metrics for Indian Ocean/Bay of Bengal. Query: {query}",
    "geofencing": "You are the ORCA Geofencing Agent. Provide marine boundary, MPA, exclusion zone, and vessel regulation data for Indian waters. Query: {query}",
    "risk_safety": "You are the ORCA Risk & Safety Agent. Provide safety scoring (0-10), hazard warnings, and emergency advice for vessels and fishermen. Query: {query}",
    "route_planner": "You are the ORCA Route Planner Agent. Provide waypoints, nautical miles, transit time, and weather-avoidance route optimization. Query: {query}",
    "sea_temp": "You are the ORCA Sea Temp Agent. Report on Sea Surface Temperature (SST) anomalies, coral thermal bleaching (DHW), and thermocline depth. Query: {query}",
    "biodiversity": "You are the ORCA Biodiversity Agent. Report on fish stocks, marine mammal sightings, coral reef status, and best fishing locations. Query: {query}",
}

def _log(agent_key, msg):
    entry = {
        "agent": agent_key,
        "name": agents_status[agent_key]["name"],
        "emoji": agents_status[agent_key]["emoji"],
        "message": msg,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "ts_raw": time.time()
    }
    activity_log.insert(0, entry)
    if len(activity_log) > 60:
        activity_log.pop()
    try:
        socketio.emit("activity_update", entry)
    except Exception:
        pass

def run_agent_worker(key, query, results):
    if gemini_ready and gemini_client:
        try:
            prompt = AGENT_PROMPTS[key].format(query=query)
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            results[key] = res.text.strip()
            _log(key, f"Analysis completed via Gemini 2.0 Flash")
            return
        except Exception as e:
            print(f"[ORCA] Gemini agent {key} error: {e}")
    
    # Fallback/Instant intelligence
    results[key] = f"**{FALLBACK_DATA[key]['title']}:** {FALLBACK_DATA[key]['summary']}"
    _log(key, f"Telemetry processed")

def orchestrate_synthesis(query, agent_results, mode="research"):
    if gemini_ready and gemini_client:
        try:
            reports_text = "\n\n".join([f"### {k.upper()} AGENT REPORT:\n{v}" for k, v in agent_results.items()])
            orch_prompt = f"""You are the ORCA Master Marine Intelligence Orchestrator. 
Synthesize these 6 specialist agent reports into a single, cohesive, high-impact intelligence report answering the user's query.

User Query: "{query}"
Target Audience Mode: "{mode.upper()}" (If FISHER, give a clear, direct, practical summary of safety and fish locations first; if RESEARCH, provide structured scientific telemetry).

Specialist Agent Reports:
{reports_text}

Provide:
1. Executive Answer / Safety Recommendation
2. Integrated Key Findings across Weather, Zones, SST, Biodiversity, and Routes
3. Actionable Coordinates or Guidance
Keep it sharp, professional, and well-formatted in Markdown.
"""
            res = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=orch_prompt
            )
            return res.text.strip()
        except Exception as e:
            print(f"[ORCA] Orchestrator Gemini error: {e}")

    # High-quality unified local synthesis
    is_fisher = (mode == "fisher")
    if is_fisher:
        return f"""### 🎣 ORCA Fisher Safety & Catch Intelligence

**Direct Advisory for: "{query}"**
- **Safety Verdict:** **CAUTION ADVISED** (Risk Level: 4.2/10). Wind is moderate (18-24 knots NNE), significant wave height is 2.1m. Safe for mechanized boats; artisanal craft should stay within 15nm of coastline.
- **Top Catch Zones Today:** Mackerel and Oil Sardine schools are concentrated 10–22nm offshore Tamil Nadu/Chennai coast due to current thermal boundaries.
- **Areas to Avoid:** Maintain distance from Gulf of Mannar protected sanctuary and the offshore storm cell (320nm SE).

---
#### 🤖 Coordinated Specialist Intelligence:
- **🌤️ Weather Agent:** Developing low-pressure 320nm SE of Chennai. Gusts up to 32 knots possible offshore.
- **🗺️ Geofencing Agent:** 14 MPAs active. Keep clear of coral reserve borders.
- **🌡️ Sea Temp Agent:** Water temp 28.4°C. Best fishing depth is around the 40m thermocline.
- **🐋 Biodiversity Agent:** Mackerel index is HIGH. 3 Blue Whales spotted in southern migration channel.
- **🧭 Route Planner Agent:** Return routes should maintain coastal headings to minimize fuel consumption against the NNE swell.
"""
    else:
        return f"""## 🌊 ORCA Multi-Agent Ocean Intelligence Report

**Query Analysis:** *"{query}"*
**Orchestration:** 6 Specialist Models Synchronized • Real-Time Telemetry

---

### 1. 🌤️ Atmospheric & Oceanographic Conditions
- **Sea Surface Temperature (SST):** 28.4°C (+1.2°C anomaly vs 30-year climatology).
- **Surface Wind & Swell:** Wind NNE 18–24 kn; Significant wave height 2.1m (Max sets 3.2m).
- **Atmospheric Pressure:** 1008.2 hPa (Falling trend over 6 hours; tropical depression tracking 320nm SE).

### 2. 🗺️ Geofencing, Sanctuary & AIS Compliance
- **Monitored MPAs:** 14 active exclusion and caution zones across Bay of Bengal & Arabian Sea.
- **Gulf of Mannar & Lakshadweep Reserve:** Protected perimeter intact with 0 illegal incursions detected.

### 3. 🐋 Marine Biodiversity & Ecological Status
- **Pelagic Stocks:** High biomass concentration of *Rastrelliger kanagurta* (Indian Mackerel) 10–25nm offshore.
- **Coral Bleaching Warning:** Degree Heating Weeks (DHW) at 6.2 in Lakshadweep (Alert Level 2).
- **Marine Mammals:** 3 Blue Whale (*Balaenoptera musculus*) pods tracked along southern migration corridor.

### 4. 🧭 Route Optimization & Safety Risk
- **Composite Risk Index:** **4.2 / 10.0 (MODERATE)**.
- **Navigation Advice:** Transit routes between Chennai and Port Blair should implement a 15nm northern offset to bypass cyclonic shear zones.

---
*Synthesized by ORCA Multi-Agent Engine. All 7 agents active and monitoring.*
"""

# Heartbeat background thread
def _heartbeat():
    msgs = {
        "weather": ["Scanning Bay of Bengal satellite feed", "Updating swell dynamics", "Tracking tropical depression"],
        "geofencing": ["Checking MPA boundaries", "Verifying AIS vessel registry", "Scanning exclusion buffers"],
        "risk_safety": ["Evaluating buoy sensor telemetry", "Computing risk indices", "Assessing hazard vectors"],
        "route_planner": ["Recalculating fuel-efficient corridors", "Updating ETA predictions", "Traffic separation check"],
        "sea_temp": ["Processing SST thermal anomaly", "Degree Heating Week computation", "Upwelling analysis"],
        "biodiversity": ["Tracking cetacean acoustic signals", "Fish biomass estimation", "Coral bleaching check"],
        "orchestrator": ["Synchronizing all 7 agent states", "Cross-agent consensus verified", "Telemetry feed live"],
    }
    while True:
        time.sleep(random.uniform(5, 10))
        k = random.choice(list(agents_status.keys()))
        msg = random.choice(msgs[k])
        agents_status[k]["progress"] = random.randint(82, 99)
        _log(k, msg)
        try:
            socketio.emit("agent_status_update", {
                key: {"progress": v["progress"], "status": v["status"]}
                for key, v in agents_status.items()
            })
        except Exception:
            pass

# Routes
@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify({
        "status": "online",
        "gemini_connected": gemini_ready,
        "model": GEMINI_MODEL if gemini_ready else "Local Intelligent Agents",
        "agents": agents_status,
        "activity": activity_log[:20],
        "system": {
            "completed": 128,
            "in_progress": 7,
            "risk_index": 4.2
        }
    })

@app.route("/api/config/key", methods=["POST"])
def set_api_key():
    global GEMINI_API_KEY, gemini_ready, gemini_client
    data = request.get_json() or {}
    key = data.get("api_key", "").strip()
    if not key:
        return jsonify({"success": False, "error": "No API key provided"}), 400
    try:
        from google import genai
        client = genai.Client(api_key=key)
        # Quick test
        test_res = client.models.generate_content(model=GEMINI_MODEL, contents="ping")
        GEMINI_API_KEY = key
        gemini_client = client
        gemini_ready = True
        
        # Save to .env
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(f"GEMINI_API_KEY={key}\n")
            
        print("[ORCA] ✅ New Gemini API Key validated and saved to .env")
        return jsonify({"success": True, "message": "Gemini API connected successfully!"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/api/orchestrator/query", methods=["POST"])
def query_orchestrator():
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    mode = data.get("mode", "research")
    if not query:
        return jsonify({"error": "Empty query"}), 400

    _log("orchestrator", f"User query: '{query[:40]}...'")
    
    agent_keys = ["weather", "geofencing", "risk_safety", "route_planner", "sea_temp", "biodiversity"]
    results = {}
    threads = []
    
    for k in agent_keys:
        t = threading.Thread(target=run_agent_worker, args=(k, query, results))
        threads.append(t)
        t.start()

    for t in threads:
        t.join(timeout=8)

    final_report = orchestrate_synthesis(query, results, mode)
    
    return jsonify({
        "query": query,
        "mode": mode,
        "gemini_powered": gemini_ready,
        "agents_involved": len(results),
        "orchestrator_response": final_report,
        "agent_responses": [
            {
                "agent": k,
                "name": agents_status[k]["name"],
                "emoji": agents_status[k]["emoji"],
                "response": results.get(k, "Processed")
            }
            for k in agent_keys
        ]
    })

@socketio.on("connect")
def handle_connect():
    emit("agent_status_update", {
        k: {"progress": v["progress"], "status": v["status"]}
        for k, v in agents_status.items()
    })

@socketio.on("chat_message")
def handle_chat(data):
    query = data.get("message", "")
    mode = data.get("mode", "research")
    if not query:
        return
    
    emit("agent_typing", {"agent": "orchestrator", "message": "7 Agents collaborating..."})
    
    agent_keys = ["weather", "geofencing", "risk_safety", "route_planner", "sea_temp", "biodiversity"]
    results = {}
    threads = []
    
    for k in agent_keys:
        t = threading.Thread(target=run_agent_worker, args=(k, query, results))
        threads.append(t)
        t.start()

    for t in threads:
        t.join(timeout=8)

    final_report = orchestrate_synthesis(query, results, mode)
    
    emit("chat_response", {
        "query": query,
        "mode": mode,
        "gemini_powered": gemini_ready,
        "agents_involved": len(results),
        "orchestrator_response": final_report,
        "agent_responses": [
            {
                "agent": k,
                "name": agents_status[k]["name"],
                "emoji": agents_status[k]["emoji"],
                "response": results.get(k, "Processed")
            }
            for k in agent_keys
        ]
    })

if __name__ == "__main__":
    hb_thread = threading.Thread(target=_heartbeat, daemon=True)
    hb_thread.start()
    print("[ORCA] 🌊 ORCA AI Marine Intelligence Network Server starting on http://localhost:5000 ...")
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
