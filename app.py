from flask import Flask, request, render_template_string
import math

app = Flask(__name__)

KNOWLEDGE_BASE = [
    {
        "project_type": "Industrial & Manufacturing",
        "case_title": "Apex Foundry Automation Bottleneck",
        "threat_category": "Supply Chain & Equipment Lead Times",
        "historical_loss_usd": 4500000,
        "keywords": ["machinery", "plant", "factory", "supply", "equipment", "automation", "iot", "plc", "hardware", "manufacturing", "assembly"],
        "summary": "Long machinery procurement lead times stalled plant operations for 8 months while fixed overhead burned capital reserves."
    },
    {
        "project_type": "Industrial & Manufacturing",
        "case_title": "Solaria Battery Gigafactory Expansion",
        "threat_category": "Environmental & Regulatory Fines",
        "historical_loss_usd": 12500000,
        "keywords": ["battery", "factory", "emissions", "license", "permit", "environment", "safety", "regulation", "chemical", "energy"],
        "summary": "Delayed environmental emissions clearing and state licensing doubled total project capital expenditure."
    },
    {
        "project_type": "Industrial & Manufacturing",
        "case_title": "Titan Petrochemical Plant Retrofit",
        "threat_category": "Escalating Operational Run-Rate",
        "historical_loss_usd": 8300000,
        "keywords": ["retrofit", "maintenance", "raw", "material", "cost", "plant", "oil", "petrochemical", "overhead", "upgrade"],
        "summary": "Unanticipated equipment maintenance and surging raw material input costs quadrupled operational overhead run-rates."
    },
    {
        "project_type": "Corporate / Company-Based",
        "case_title": "GlobalLogistics ERP Migration",
        "threat_category": "Vendor Lock-In & Budget Expansion",
        "historical_loss_usd": 6200000,
        "keywords": ["erp", "vendor", "consultant", "migration", "logistics", "enterprise", "software", "billing", "contract", "budget"],
        "summary": "External software integrators repeatedly escalated consulting fees mid-cycle, creating an unsustainable management budget deficit."
    },
    {
        "project_type": "Corporate / Company-Based",
        "case_title": "Meridian Healthcare Group Restructure",
        "threat_category": "Employee Friction & Management Churn",
        "historical_loss_usd": 2100000,
        "keywords": ["restructure", "employee", "team", "hiring", "management", "churn", "staff", "culture", "reorganization", "healthcare"],
        "summary": "Key department leads resigned during reorganization, slowing execution velocity and dropping operational delivery by 40%."
    },
    {
        "project_type": "Corporate / Company-Based",
        "case_title": "Vanguard Retail Automation Project",
        "threat_category": "Executive Misalignment & Governance Failure",
        "historical_loss_usd": 3900000,
        "keywords": ["retail", "inventory", "strategy", "operations", "governance", "automation", "delivery", "ownership", "management"],
        "summary": "Unclear project ownership between operations and strategy teams led to redundant spending and dropped deliveries."
    },
    {
        "project_type": "Tech / Software Development",
        "case_title": "FinFlow Core Banking Cloud Re-platform",
        "threat_category": "Scalability Bottlenecks & Outages",
        "historical_loss_usd": 1800000,
        "keywords": ["cloud", "kubernetes", "microservices", "scaling", "outage", "banking", "payment", "traffic", "backend", "api", "migration"],
        "summary": "Architecture crashed during high-volume production traffic; emergency rebuilding required an additional 6 months of capital."
    },
    {
        "project_type": "Tech / Software Development",
        "case_title": "NeuroTech Diagnostic Suite Rollout",
        "threat_category": "Data Compliance (GDPR/HIPAA) Breach",
        "historical_loss_usd": 3100000,
        "keywords": ["data", "privacy", "security", "gdpr", "hipaa", "health", "encryption", "audit", "compliance", "ai", "model"],
        "summary": "Security audits found unencrypted health records; regulators issued massive stop-work orders and compliance penalties."
    },
    {
        "project_type": "Tech / Software Development",
        "case_title": "AeroFleet Telematics Engine Redesign",
        "threat_category": "Technical Debt & Architecture Redesign",
        "historical_loss_usd": 1450000,
        "keywords": ["rewrite", "refactor", "legacy", "code", "deadline", "telematics", "architecture", "debt", "scope", "auth", "app"],
        "summary": "Developers attempted a complete rewrite instead of modular refactoring, missing go-to-market milestones by over a year."
    }
]

def calculate_risk(project_type, capex, mgmt_cost, opex_monthly, timeline, headcount, regulatory):
    annual_burn = mgmt_cost + (opex_monthly * 12)
    burn_ratio = annual_burn / max(capex, 1)
    score = 0.12
    if burn_ratio > 1.1:
        score += 0.30
    elif burn_ratio > 0.7:
        score += 0.18
    if regulatory >= 7:
        score += 0.24
    elif regulatory >= 4:
        score += 0.12
    if timeline > 24:
        score += 0.14
    elif timeline > 12:
        score += 0.07
    if headcount > 80:
        score += 0.08
    if project_type == "Industrial & Manufacturing":
        score += 0.08
    prob = 1 / (1 + math.exp(-((score - 0.45) * 6)))
    return round(min(max(prob * 100, 5.0), 96.0), 1), annual_burn, round(burn_ratio * 100, 1)

def match_threats(project_type, desc):
    tokens = set(desc.lower().replace(",", " ").replace(".", " ").split())
    pool = [c for c in KNOWLEDGE_BASE if c["project_type"] == project_type] or KNOWLEDGE_BASE
    scored = []
    for case in pool:
        hits = sum(1 for kw in case["keywords"] if kw in tokens or kw in desc.lower())
        confidence = min(38 + hits * 14, 97)
        scored.append({**case, "confidence": confidence})
    scored.sort(key=lambda x: (x["confidence"], x["historical_loss_usd"]), reverse=True)
    return scored[:3]

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Risk Analyzer</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
  body {
    min-height: 100vh;
    background: linear-gradient(135deg, #0b0f2a 0%, #1a1040 50%, #0f172a 100%);
    color: #f1f5f9;
    padding: 28px 20px 60px;
  }
  .container { max-width: 1180px; margin: 0 auto; }
  header { text-align: center; margin-bottom: 28px; }
  header h1 {
    font-size: 2.6rem;
    background: linear-gradient(90deg, #60a5fa, #a78bfa, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
  }
  header p { color: #cbd5e1; font-size: 1.05rem; }
  .card {
    background: rgba(30, 41, 75, 0.72);
    border: 1px solid rgba(129, 140, 248, 0.28);
    border-radius: 18px;
    padding: 24px;
    backdrop-filter: blur(10px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    margin-bottom: 22px;
  }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
  .grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 22px; }
  label { display: block; font-size: 0.92rem; color: #c7d2fe; margin-bottom: 6px; font-weight: 600; }
  input, select, textarea {
    width: 100%;
    padding: 12px 14px;
    border-radius: 10px;
    border: 1px solid rgba(96, 165, 250, 0.4);
    background: rgba(15, 23, 42, 0.85);
    color: #f8fafc;
    font-size: 1rem;
    margin-bottom: 14px;
  }
  textarea { min-height: 84px; resize: vertical; }
  button {
    width: 100%;
    padding: 15px 24px;
    font-size: 1.15rem;
    font-weight: 700;
    color: #ffffff;
    background: linear-gradient(90deg, #3b82f6, #7c3aed);
    border: none;
    border-radius: 12px;
    cursor: pointer;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  button:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(99, 102, 241, 0.5); }
  .kpi {
    background: linear-gradient(145deg, rgba(37, 99, 235, 0.25), rgba(124, 58, 237, 0.25));
    border: 1px solid rgba(167, 139, 250, 0.35);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
  }
  .kpi .label { color: #cbd5e1; font-size: 0.9rem; margin-bottom: 6px; }
  .kpi .value { font-size: 1.95rem; font-weight: 800; color: #93c5fd; }
  .kpi .value.high { color: #f87171; }
  .kpi .value.mid { color: #facc15; }
  .kpi .value.low { color: #34d399; }
  h2 { font-size: 1.3rem; color: #e0e7ff; margin-bottom: 14px; }
  table { width: 100%; border-collapse: collapse; margin-top: 8px; }
  th, td { padding: 12px; text-align: left; border-bottom: 1px solid rgba(148, 163, 184, 0.2); }
  th { color: #a5b4fc; font-size: 0.9rem; }
  .threat-item {
    background: rgba(15, 23, 42, 0.65);
    border-left: 4px solid #818cf8;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 12px;
  }
  .threat-item h3 { font-size: 1.05rem; color: #93c5fd; margin-bottom: 6px; }
  .threat-item p { color: #cbd5e1; font-size: 0.95rem; line-height: 1.45; }
  .badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    background: rgba(124, 58, 237, 0.35);
    color: #e9d5ff;
    font-size: 0.82rem;
    margin-left: 8px;
  }
  .chart-wrap { max-height: 290px; display: flex; justify-content: center; }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🛡️ Risk Analyzer</h1>
    <p>Predictive Threat Detection & Pre-Mortem Intelligence across Industrial, Corporate, and Tech Projects</p>
  </header>

  <form method="POST" class="card">
    <div class="grid-2">
      <div>
        <label>Project Category</label>
        <select name="project_type">
          {% for opt in options %}
            <option value="{{ opt }}" {% if form.project_type == opt %}selected{% endif %}>{{ opt }}</option>
          {% endfor %}
        </select>

        <label>Project Strategy & Scope Description</label>
        <textarea name="project_desc">{{ form.project_desc }}</textarea>

        <label>Execution Timeline (Months): {{ form.timeline }}</label>
        <input type="number" name="timeline" min="1" max="60" value="{{ form.timeline }}" required>
      </div>
      <div>
        <label>Capital Expenditure / Setup Budget ($)</label>
        <input type="number" name="capex" min="10000" step="25000" value="{{ form.capex }}" required>

        <label>Management & Consultant Costs ($)</label>
        <input type="number" name="mgmt_cost" min="5000" step="10000" value="{{ form.mgmt_cost }}" required>

        <label>Monthly Operational Run-Rate ($)</label>
        <input type="number" name="opex_monthly" min="1000" step="5000" value="{{ form.opex_monthly }}" required>

        <div class="grid-2">
          <div>
            <label>Team Headcount</label>
            <input type="number" name="headcount" min="1" max="500" value="{{ form.headcount }}" required>
          </div>
          <div>
            <label>Regulatory Score (1–10)</label>
            <input type="number" name="regulatory" min="1" max="10" value="{{ form.regulatory }}" required>
          </div>
        </div>
      </div>
    </div>
    <button type="submit">Run Threat Analysis</button>
  </form>

  {% if result %}
  <div class="grid-4">
    <div class="kpi">
      <div class="label">Predicted Failure / Delay Risk</div>
      <div class="value {% if result.prob >= 65 %}high{% elif result.prob >= 35 %}mid{% else %}low{% endif %}">{{ result.prob }}%</div>
    </div>
    <div class="kpi">
      <div class="label">First-Year Burn Commitment</div>
      <div class="value">${{ "{:,.0f}".format(result.annual_burn) }}</div>
    </div>
    <div class="kpi">
      <div class="label">Burn-to-Capital Ratio</div>
      <div class="value">{{ result.burn_ratio }}%</div>
    </div>
    <div class="kpi">
      <div class="label">Regulatory Exposure</div>
      <div class="value">{{ form.regulatory }} / 10</div>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Budget Allocation Breakdown</h2>
      <div class="chart-wrap">
        <canvas id="budgetChart"></canvas>
      </div>
    </div>
    <div class="card">
      <h2>Historical Loss by Matched Threat ($)</h2>
      <div class="chart-wrap">
        <canvas id="lossChart"></canvas>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Matched Historical Threat Precedents</h2>
    <table>
      <thead>
        <tr>
          <th>Case Title</th>
          <th>Threat Category</th>
          <th>Historical Loss</th>
          <th>Match Score</th>
        </tr>
      </thead>
      <tbody>
        {% for t in result.threats %}
        <tr>
          <td>{{ t.case_title }}</td>
          <td>{{ t.threat_category }}</td>
          <td>${{ "{:,.0f}".format(t.historical_loss_usd) }}</td>
          <td>{{ t.confidence }}%</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>Deep-Dive Root Cause Analysis</h2>
    {% for t in result.threats %}
    <div class="threat-item">
      <h3>⚠️ {{ t.case_title }} <span class="badge">{{ t.threat_category }}</span></h3>
      <p>{{ t.summary }} <strong>Documented Loss: ${{ "{:,.0f}".format(t.historical_loss_usd) }}</strong></p>
    </div>
    {% endfor %}
  </div>

  <script>
    new Chart(document.getElementById('budgetChart'), {
      type: 'doughnut',
      data: {
        labels: ['Capex Budget', 'Management Cost', 'Year 1 Opex'],
        datasets: [{
          data: [{{ form.capex }}, {{ form.mgmt_cost }}, {{ form.opex_monthly * 12 }}],
          backgroundColor: ['#3b82f6', '#8b5cf6', '#38bdf8'],
          borderWidth: 0
        }]
      },
      options: { plugins: { legend: { labels: { color: '#e2e8f0' } } } }
    });

    new Chart(document.getElementById('lossChart'), {
      type: 'bar',
      data: {
        labels: [{% for t in result.threats %}"{{ t.threat_category }}"{% if not loop.last %},{% endif %}{% endfor %}],
        datasets: [{
          label: 'Loss (USD)',
          data: [{% for t in result.threats %}{{ t.historical_loss_usd }}{% if not loop.last %},{% endif %}{% endfor %}],
          backgroundColor: ['#6366f1', '#3b82f6', '#a78bfa'],
          borderRadius: 8
        }]
      },
      options: {
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#cbd5e1' }, grid: { color: 'rgba(148,163,184,0.1)' } },
          y: { ticks: { color: '#cbd5e1' }, grid: { color: 'rgba(148,163,184,0.1)' } }
        }
      }
    });
  </script>
  {% endif %}
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    options = [
        "Industrial & Manufacturing",
        "Corporate / Company-Based",
        "Tech / Software Development"
    ]
    form = {
        "project_type": "Tech / Software Development",
        "project_desc": "Migrating legacy distributed microservices to Kubernetes while refactoring authentication and payment flows.",
        "capex": 1200000,
        "mgmt_cost": 250000,
        "opex_monthly": 35000,
        "timeline": 18,
        "headcount": 20,
        "regulatory": 5
    }
    result = None
    if request.method == "POST":
        form = {
            "project_type": request.form.get("project_type", options[0]),
            "project_desc": request.form.get("project_desc", ""),
            "capex": int(request.form.get("capex", 1000000)),
            "mgmt_cost": int(request.form.get("mgmt_cost", 200000)),
            "opex_monthly": int(request.form.get("opex_monthly", 30000)),
            "timeline": int(request.form.get("timeline", 12)),
            "headcount": int(request.form.get("headcount", 15)),
            "regulatory": int(request.form.get("regulatory", 5))
        }
        prob, annual_burn, burn_ratio = calculate_risk(
            form["project_type"],
            form["capex"],
            form["mgmt_cost"],
            form["opex_monthly"],
            form["timeline"],
            form["headcount"],
            form["regulatory"]
        )
        threats = match_threats(form["project_type"], form["project_desc"])
        result = {
            "prob": prob,
            "annual_burn": annual_burn,
            "burn_ratio": burn_ratio,
            "threats": threats
        }
    return render_template_string(HTML, options=options, form=form, result=result)

if __name__ == "__main__":
    app.run(debug=True)
