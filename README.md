# 💰 SmartSave AI – Personal Finance & Saving Advisor System

> **Final Year / 4th Semester AI Project**
> Built with Python · Streamlit · SQLite · Plotly

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Load Sample Data (Optional)
```bash
python sample_data.py
```

### 3. Run the App
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 📁 Project Structure

```
smartsave_ai/
├── app.py                  # Main Streamlit app & routing
├── requirements.txt        # Python dependencies
├── sample_data.py          # Demo data loader
├── smartsave.db            # SQLite database (auto-created)
│
├── pages/
│   ├── 1_profile.py        # User profile setup
│   ├── 2_expenses.py       # Expense entry module
│   ├── 3_dashboard.py      # Main dashboard with charts
│   ├── 4_goals.py          # Goal predictor
│   ├── 5_report.py         # Report generator & download
│   └── 6_insights.py       # Smart insights & alerts
│
└── utils/
    ├── database.py         # SQLite CRUD operations
    ├── ai_engine.py        # AI scoring, advice, prediction
    ├── charts.py           # Plotly chart builders
    └── report_gen.py       # Text report generator
```

---

## 🧩 Modules Implemented

| # | Module | Status |
|---|--------|--------|
| 1 | User Profile | ✅ |
| 2 | Expense Input (7 categories) | ✅ |
| 3 | Auto Categorization (Essential / Non-Essential) | ✅ |
| 4 | Financial Health Score (0–100) | ✅ |
| 5 | Overspending Detection | ✅ |
| 6 | Saving Potential Calculator | ✅ |
| 7 | AI Financial Advisor | ✅ |
| 8 | Goal Achievement Predictor | ✅ |
| 9 | Dashboard Visualization | ✅ |
| 10 | Monthly Report Generator | ✅ |

### Optional AI Features
- ✅ Spending pattern detection
- ✅ Risk prediction (Low / Medium / High)
- ✅ Peer comparison
- ✅ Smart alerts system

---

## 🗄️ Database Tables

- **users** – profile, income, goal
- **expenses** – category, amount, date
- **goals** – target, current savings
- **monthly_reports** – archived monthly snapshots

---

## 🎓 Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Streamlit | Web UI framework |
| SQLite | Database |
| Plotly | Interactive charts |
| Pandas | Data handling |

---

*SmartSave AI © 2025 – Final Year AI Project*
