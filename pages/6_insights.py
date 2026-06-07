import streamlit as st
from utils.database import get_user, get_expenses
from utils.ai_engine import (compute_health_score, detect_overspending,
                              saving_potential, detect_risk_level,
                              get_peer_comparison, CATEGORY_MAP, RECOMMENDED_RATIOS)

def section_label(text):
    st.markdown(
        f'<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.09em;margin:0 0 12px;">{text}</p>',
        unsafe_allow_html=True
    )

def status_dot(color):
    return (
        f'<span style="display:inline-block;width:7px;height:7px;border-radius:50%;'
        f'background:{color};margin-right:8px;vertical-align:middle;"></span>'
    )

def show():
    st.markdown(
        '<div style="padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        '<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        'font-family:Inter,sans-serif;">Insights</h1>'
        '<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">'
        'Spending patterns, benchmark comparisons, and smart alerts</p>'
        '</div>',
        unsafe_allow_html=True
    )

    uid = st.session_state.get("user_id")
    if not uid:
        st.info("Please set up your user profile first.")
        return

    user     = get_user(uid)
    expenses = get_expenses(uid)

    if not expenses:
        st.info("Add your monthly expenses first.")
        return

    income  = user["income"]
    health  = compute_health_score(income, expenses)
    alerts  = detect_overspending(income, expenses)
    pot     = saving_potential(income, expenses)
    risk    = detect_risk_level(health["score"], health["savings_ratio"])
    peer    = get_peer_comparison(income)
    total_e = sum(expenses.values())
    savings = income - total_e

    essential_total = sum(v for k, v in expenses.items() if CATEGORY_MAP.get(k) == "Essential")
    ne_total        = sum(v for k, v in expenses.items() if CATEGORY_MAP.get(k) == "Non-Essential")
    ess_pct = essential_total / income * 100 if income else 0
    ne_pct  = ne_total / income * 100 if income else 0

    # ── Spending Pattern Cards ────────────────────────────────────────────────
    section_label("Spending Pattern Analysis")

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:20px 22px;text-align:center;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:10px;font-weight:600;">Essential Spending</div>'
            f'<div style="font-size:1.75rem;font-weight:700;color:#2563EB;line-height:1;">{ess_pct:.1f}%</div>'
            f'<div style="font-size:0.75rem;color:#64748B;margin-top:5px;">PKR {essential_total:,.0f}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with p2:
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:20px 22px;text-align:center;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:10px;font-weight:600;">Non-Essential Spending</div>'
            f'<div style="font-size:1.75rem;font-weight:700;color:#F59E0B;line-height:1;">{ne_pct:.1f}%</div>'
            f'<div style="font-size:0.75rem;color:#64748B;margin-top:5px;">PKR {ne_total:,.0f}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with p3:
        following = ess_pct <= 55 and ne_pct <= 35
        rule_color = "#10B981" if following else "#F59E0B"
        rule_text  = "Following 50/30/20 Rule" if following else "Review Budget Rule"
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:20px 22px;text-align:center;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:10px;font-weight:600;">Budget Rule</div>'
            f'<div style="font-size:0.9rem;font-weight:700;color:{rule_color};">{rule_text}</div>'
            f'<div style="font-size:0.74rem;color:#64748B;margin-top:8px;">50% Needs / 30% Wants / 20% Save</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Category vs Benchmark ─────────────────────────────────────────────────
    section_label("Category vs Benchmark")

    st.markdown(
        '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;padding:20px 22px;">',
        unsafe_allow_html=True
    )

    for cat, amt in expenses.items():
        pct       = amt / income * 100 if income else 0
        rec       = RECOMMENDED_RATIOS.get(cat, 0.05) * 100
        diff      = pct - rec
        bar_pct   = min(100, pct / rec * 100) if rec else 0
        bar_color = "#10B981" if diff <= 0 else "#F59E0B" if diff <= 5 else "#EF4444"
        dot_color = bar_color
        status_text = f"+{diff:.1f}% over limit" if diff > 0 else "Within limit"

        # Needle position as percentage of bar (where recommended line is)
        needle_left = min(98, max(2, rec))

        st.markdown(
            f'<div style="margin-bottom:18px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:7px;">'
            f'<div style="display:flex;align-items:center;">'
            f'{status_dot(dot_color)}'
            f'<span style="font-size:0.82rem;font-weight:600;color:#CBD5E1;">{cat}</span>'
            f'</div>'
            f'<div style="text-align:right;">'
            f'<span style="font-size:0.78rem;color:{bar_color};font-weight:600;">{status_text}</span>'
            f'<span style="font-size:0.72rem;color:#475569;margin-left:10px;">'
            f'{pct:.1f}% used &nbsp;/&nbsp; {rec:.1f}% limit</span>'
            f'</div>'
            f'</div>'
            f'<div style="background:#334155;border-radius:99px;height:6px;position:relative;">'
            f'<div style="background:{bar_color};height:6px;border-radius:99px;width:{min(100,bar_pct):.0f}%;"></div>'
            f'<div style="position:absolute;top:-2px;left:{needle_left:.0f}%;'
            f'width:2px;height:10px;background:rgba(255,255,255,0.35);border-radius:1px;"></div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Smart Alerts ──────────────────────────────────────────────────────────
    section_label("Smart Alerts")

    smart_alerts = []

    if savings < 0:
        smart_alerts.append((
            "Spending Deficit",
            f"You are spending PKR {-savings:,.0f} more than you earn. Immediate action required.",
            "#EF4444"
        ))
    if health["savings_ratio"] < 10:
        smart_alerts.append((
            "Low Savings Rate",
            "Savings below 10% of income — below the minimum recommended threshold.",
            "#EF4444"
        ))
    if ne_total / income > 0.35 if income else False:
        smart_alerts.append((
            "Lifestyle Inflation Detected",
            f"Non-essential spending is {ne_pct:.1f}% of income. Recommended maximum is 30%.",
            "#F59E0B"
        ))
    combined_leisure = (expenses.get("Entertainment", 0) + expenses.get("Shopping", 0))
    if combined_leisure / income > 0.20 if income else False:
        smart_alerts.append((
            "Discretionary Spending High",
            f"Entertainment and Shopping combined = {combined_leisure/income*100:.1f}% of income. "
            f"Consider a 25-30% reduction.",
            "#F59E0B"
        ))
    if health["savings_ratio"] >= 25:
        smart_alerts.append((
            "Strong Savings Rate",
            "You are saving over 25% of income. Consider allocating surplus to investments.",
            "#10B981"
        ))
    if not smart_alerts:
        smart_alerts.append((
            "No Alerts",
            "All financial indicators are within healthy ranges. Maintain current habits.",
            "#10B981"
        ))

    for title, msg, color in smart_alerts:
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;'
            f'border-left:3px solid {color};border-radius:0 8px 8px 0;'
            f'padding:12px 16px;margin-bottom:8px;">'
            f'<div style="font-size:0.82rem;font-weight:600;color:#E2E8F0;margin-bottom:3px;'
            f'display:flex;align-items:center;">'
            f'{status_dot(color)}{title}</div>'
            f'<div style="font-size:0.78rem;color:#64748B;padding-left:15px;">{msg}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Risk Summary ──────────────────────────────────────────────────────────
    section_label("Risk Summary")

    rc1, rc2, rc3 = st.columns(3)
    with rc1:
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:18px 20px;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:8px;font-weight:600;">Overall Risk</div>'
            f'<div style="font-size:1rem;font-weight:700;color:{risk["color"]};">{risk["level"]}</div>'
            f'<div style="font-size:0.74rem;color:#64748B;margin-top:4px;">{risk["description"]}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with rc2:
        peer_diff  = health["savings_ratio"] - peer["peer_saving_pct"]
        pd_color   = "#10B981" if peer_diff >= 0 else "#EF4444"
        pd_sign    = "+" if peer_diff >= 0 else ""
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:18px 20px;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:8px;font-weight:600;">vs Peer Average</div>'
            f'<div style="font-size:1rem;font-weight:700;color:{pd_color};">'
            f'{pd_sign}{peer_diff:.1f}% savings</div>'
            f'<div style="font-size:0.74rem;color:#64748B;margin-top:4px;">'
            f'Peer avg: {peer["peer_saving_pct"]}%</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with rc3:
        oa = len(alerts)
        oa_color = "#10B981" if oa == 0 else "#F59E0B" if oa <= 2 else "#EF4444"
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:18px 20px;">'
            f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.08em;margin-bottom:8px;font-weight:600;">Overspending Categories</div>'
            f'<div style="font-size:1rem;font-weight:700;color:{oa_color};">{oa} categor{"y" if oa==1 else "ies"}</div>'
            f'<div style="font-size:0.74rem;color:#64748B;margin-top:4px;">'
            f'{"None detected" if oa == 0 else "Require attention"}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
