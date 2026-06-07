"""
AI Engine – rule-based + scoring logic for SmartSave AI
"""

CATEGORY_MAP = {
    "Rent":          "Essential",
    "Food":          "Essential",
    "Transport":     "Essential",
    "Bills":         "Essential",
    "Shopping":      "Non-Essential",
    "Entertainment": "Non-Essential",
    "Other":         "Non-Essential",
}

RECOMMENDED_RATIOS = {
    "Rent":          0.30,
    "Food":          0.15,
    "Transport":     0.10,
    "Bills":         0.10,
    "Shopping":      0.10,
    "Entertainment": 0.05,
    "Other":         0.05,
}

PEER_SAVINGS = {
    (0, 30000):        0.12,
    (30000, 60000):    0.18,
    (60000, 100000):   0.22,
    (100000, 999999):  0.28,
}

def categorize_expenses(expenses: dict) -> dict:
    return {cat: CATEGORY_MAP.get(cat, "Non-Essential") for cat in expenses}

def compute_health_score(income: float, expenses: dict) -> dict:
    total_expense = sum(expenses.values())
    savings = income - total_expense
    savings_ratio = savings / income if income else 0

    # ── savings component (40 pts) ──────────────────────────────────────────
    if savings_ratio >= 0.30:
        savings_score = 40
    elif savings_ratio >= 0.20:
        savings_score = 30
    elif savings_ratio >= 0.10:
        savings_score = 20
    elif savings_ratio >= 0:
        savings_score = 10
    else:
        savings_score = 0

    # ── spending distribution component (40 pts) ────────────────────────────
    distribution_score = 40
    for cat, amount in expenses.items():
        ratio = amount / income if income else 0
        rec   = RECOMMENDED_RATIOS.get(cat, 0.05)
        over  = max(0, ratio - rec)
        distribution_score -= min(8, over * 100)
    distribution_score = max(0, distribution_score)

    # ── consistency bonus (20 pts) ──────────────────────────────────────────
    non_essential_total = sum(
        v for k, v in expenses.items()
        if CATEGORY_MAP.get(k) == "Non-Essential"
    )
    ne_ratio = non_essential_total / income if income else 0
    consistency_score = max(0, 20 - ne_ratio * 60)

    total = int(savings_score + distribution_score + consistency_score)
    total = max(0, min(100, total))

    if total >= 80:
        label, color = "Excellent 🌟", "#00C896"
    elif total >= 60:
        label, color = "Good ✅", "#4FC3F7"
    elif total >= 40:
        label, color = "Warning ⚠️", "#FFB300"
    else:
        label, color = "Risk 🔴", "#FF5252"

    return {
        "score": total,
        "label": label,
        "color": color,
        "savings_ratio": round(savings_ratio * 100, 1),
        "savings_score": round(savings_score, 1),
        "distribution_score": round(distribution_score, 1),
        "consistency_score": round(consistency_score, 1),
    }

def detect_overspending(income: float, expenses: dict) -> list:
    alerts = []
    for cat, amount in expenses.items():
        ratio = amount / income if income else 0
        rec   = RECOMMENDED_RATIOS.get(cat, 0.05)
        if ratio > rec:
            excess = (ratio - rec) * 100
            alerts.append({
                "category":    cat,
                "amount":      amount,
                "ratio":       round(ratio * 100, 1),
                "recommended": round(rec * 100, 1),
                "excess_pct":  round(excess, 1),
            })
    return sorted(alerts, key=lambda x: x["excess_pct"], reverse=True)

def saving_potential(income: float, expenses: dict) -> dict:
    total_expense  = sum(expenses.values())
    current_saving = income - total_expense

    non_essential = {
        k: v for k, v in expenses.items()
        if CATEGORY_MAP.get(k) == "Non-Essential"
    }
    possible_cut    = sum(non_essential.values()) * 0.25
    improved_saving = current_saving + possible_cut

    return {
        "current_saving":    round(current_saving, 2),
        "possible_cut":      round(possible_cut, 2),
        "improved_saving":   round(improved_saving, 2),
        "current_saving_pct":  round(current_saving / income * 100, 1) if income else 0,
        "improved_saving_pct": round(improved_saving / income * 100, 1) if income else 0,
    }

def generate_advice(income: float, expenses: dict, health: dict, alerts: list) -> list:
    advice = []
    total_expense = sum(expenses.values())
    savings = income - total_expense

    if health["score"] < 40:
        advice.append(("🚨 Critical", "Your finances are at high risk. Immediate action required to avoid debt.", "red"))
    elif health["score"] < 60:
        advice.append(("⚠️ Warning", "You are overspending in multiple areas. Start tracking daily expenses.", "orange"))

    for alert in alerts[:3]:
        advice.append((
            f"💸 Cut {alert['category']}",
            f"You're spending {alert['ratio']}% of income on {alert['category']} "
            f"(recommended: {alert['recommended']}%). "
            f"Reducing by {alert['excess_pct']:.0f}% can save PKR {alert['amount']*0.25:,.0f}/month.",
            "orange"
        ))

    savings_ratio = savings / income if income else 0
    if savings_ratio < 0.20:
        advice.append(("💰 Boost Savings", "Aim for the 50-30-20 rule: 50% needs, 30% wants, 20% savings.", "blue"))

    if expenses.get("Entertainment", 0) / income > 0.08:
        advice.append(("🎬 Entertainment", "Consider free or low-cost entertainment alternatives to reduce this cost.", "purple"))

    if expenses.get("Shopping", 0) / income > 0.10:
        advice.append(("🛍️ Shopping", "Use the 24-hour rule: wait a day before any non-essential purchase.", "purple"))

    if savings > 0:
        advice.append(("📈 Invest Surplus", "Consider putting 50% of your savings into a high-yield savings account or mutual fund.", "green"))

    advice.append(("📆 Monthly Budget", "Create a written budget at the start of each month and track every expense.", "blue"))

    return advice

def predict_goal(target_amount: float, monthly_saving: float, goal_name: str) -> dict:
    if monthly_saving <= 0:
        return {"months": None, "years": None, "feasible": False, "message": "You need positive savings to achieve this goal."}

    months = target_amount / monthly_saving
    years  = months / 12

    if months <= 6:
        urgency = "Very Soon 🚀"
    elif months <= 18:
        urgency = "Short-Term 📅"
    elif months <= 36:
        urgency = "Medium-Term 🎯"
    else:
        urgency = "Long-Term 🏔️"

    return {
        "months":   round(months, 1),
        "years":    round(years, 1),
        "urgency":  urgency,
        "feasible": True,
        "message":  f"At your current saving rate, you'll reach your {goal_name} goal in {round(months)} months.",
        "boosted_months": round(target_amount / (monthly_saving * 1.25), 1),
    }

def get_peer_comparison(income: float) -> dict:
    for (lo, hi), pct in PEER_SAVINGS.items():
        if lo <= income < hi:
            return {"peer_saving_pct": round(pct * 100, 1), "peer_saving_amount": round(income * pct, 2)}
    return {"peer_saving_pct": 20.0, "peer_saving_amount": round(income * 0.20, 2)}

def detect_risk_level(health_score: int, savings_ratio: float) -> dict:
    if health_score >= 70 and savings_ratio >= 15:
        return {"level": "Low Risk", "color": "#00C896", "icon": "🟢", "description": "Your finances are in great shape."}
    elif health_score >= 50:
        return {"level": "Medium Risk", "color": "#FFB300", "icon": "🟡", "description": "Some areas need improvement."}
    else:
        return {"level": "High Risk", "color": "#FF5252", "icon": "🔴", "description": "Immediate financial restructuring needed."}
