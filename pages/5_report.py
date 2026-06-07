import streamlit as st
from datetime import datetime
from utils.database import get_user, get_expenses, save_report
from utils.ai_engine import (compute_health_score, detect_overspending,
                              saving_potential, generate_advice,
                              detect_risk_level, get_peer_comparison, CATEGORY_MAP)
from utils.report_gen import generate_text_report
import re

EMOJI_RE = re.compile(
    r"[\U00010000-\U0010ffff\u2600-\u26FF\u2700-\u27BF]",
    flags=re.UNICODE
)

def clean(s):
    return EMOJI_RE.sub("", s).strip().lstrip("#: ").strip()

def show():
    st.markdown(
        '<div style="padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        '<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        'font-family:Inter,sans-serif;">Financial Report</h1>'
        '<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">'
        'Monthly summary, analysis, and downloadable report</p>'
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
    advice  = generate_advice(income, expenses, health, alerts)
    risk    = detect_risk_level(health["score"], health["savings_ratio"])
    peer    = get_peer_comparison(income)
    total_e = sum(expenses.values())
    savings = income - total_e
    month   = datetime.now().strftime("%B %Y")

    # ── Report header card ────────────────────────────────────────────────────
    st.markdown(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
        f'padding:24px 26px;margin-bottom:20px;">'
        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:20px;">'
        f'<div>'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.1em;font-weight:600;margin-bottom:6px;">Financial Report</div>'
        f'<div style="font-size:1.35rem;font-weight:700;color:#F8FAFC;">{user["name"]}</div>'
        f'<div style="font-size:0.78rem;color:#64748B;margin-top:2px;">'
        f'{user["occupation"]} &nbsp;&middot;&nbsp; {month}</div>'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div style="font-size:2rem;font-weight:800;color:{health["color"]};line-height:1;">'
        f'{health["score"]}</div>'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-top:3px;">Health Score</div>'
        f'</div>'
        f'</div>'

        f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;">'
        f'<div style="background:#0F172A;border:1px solid #334155;border-radius:8px;'
        f'padding:14px 16px;">'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-bottom:6px;">Income</div>'
        f'<div style="font-size:1.05rem;font-weight:700;color:#10B981;">PKR {income:,.0f}</div>'
        f'</div>'
        f'<div style="background:#0F172A;border:1px solid #334155;border-radius:8px;'
        f'padding:14px 16px;">'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-bottom:6px;">Expenses</div>'
        f'<div style="font-size:1.05rem;font-weight:700;color:#EF4444;">PKR {total_e:,.0f}</div>'
        f'</div>'
        f'<div style="background:#0F172A;border:1px solid #334155;border-radius:8px;'
        f'padding:14px 16px;">'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-bottom:6px;">Net Savings</div>'
        f'<div style="font-size:1.05rem;font-weight:700;color:#2563EB;">PKR {savings:,.0f}</div>'
        f'</div>'
        f'<div style="background:#0F172A;border:1px solid #334155;border-radius:8px;'
        f'padding:14px 16px;">'
        f'<div style="font-size:0.65rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-bottom:6px;">Risk Level</div>'
        f'<div style="font-size:1.05rem;font-weight:700;color:{risk["color"]};">{risk["level"]}</div>'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Expense Breakdown Table ───────────────────────────────────────────────
    st.markdown(
        '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        'letter-spacing:0.09em;margin:0 0 12px;">Expense Breakdown</p>',
        unsafe_allow_html=True
    )

    alerted_cats = {a["category"] for a in alerts}

    # Build table HTML
    rows = ""
    for cat, amt in expenses.items():
        pct      = amt / income * 100
        cat_type = CATEGORY_MAP.get(cat, "Non-Essential")
        is_over  = cat in alerted_cats
        status_color = "#EF4444" if is_over else "#10B981"
        status_label = "Over Limit" if is_over else "Within Limit"
        badge_color  = "#2563EB" if cat_type == "Essential" else "#F59E0B"

        rows += (
            f'<tr>'
            f'<td>{cat}</td>'
            f'<td><span style="background:{badge_color}18;color:{badge_color};'
            f'font-size:0.65rem;padding:2px 7px;border-radius:4px;font-weight:600;'
            f'letter-spacing:0.05em;text-transform:uppercase;">{cat_type}</span></td>'
            f'<td>PKR {amt:,.0f}</td>'
            f'<td style="color:#94A3B8;">{pct:.1f}%</td>'
            f'<td><span style="color:{status_color};font-weight:600;font-size:0.78rem;">'
            f'{status_label}</span></td>'
            f'</tr>'
        )

    total_row = (
        f'<tr style="border-top:2px solid #334155 !important;">'
        f'<td><strong style="color:#F8FAFC;">Total</strong></td>'
        f'<td></td>'
        f'<td><strong style="color:#F8FAFC;">PKR {total_e:,.0f}</strong></td>'
        f'<td><strong style="color:#F8FAFC;">{total_e/income*100:.1f}%</strong></td>'
        f'<td><strong style="color:#10B981;">Savings: PKR {savings:,.0f}</strong></td>'
        f'</tr>'
    )

    st.markdown(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
        f'overflow:hidden;margin-bottom:20px;">'
        f'<table class="data-table" style="width:100%;border-collapse:collapse;">'
        f'<thead><tr>'
        f'<th>Category</th><th>Type</th><th>Amount</th><th>% Income</th><th>Status</th>'
        f'</tr></thead>'
        f'<tbody>{rows}{total_row}</tbody>'
        f'</table>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── AI Recommendations Summary ────────────────────────────────────────────
    st.markdown(
        '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        'letter-spacing:0.09em;margin:0 0 12px;">AI Recommendations</p>',
        unsafe_allow_html=True
    )

    sev_colors = {"red":"#EF4444","orange":"#F59E0B","blue":"#2563EB",
                  "green":"#10B981","purple":"#8B5CF6"}

    rec_cols = st.columns(2)
    for i, (title, text, color) in enumerate(advice):
        c = sev_colors.get(color, "#2563EB")
        clean_title = clean(title)
        with rec_cols[i % 2]:
            st.markdown(
                f'<div style="background:#1E293B;border:1px solid #334155;'
                f'border-left:3px solid {c};border-radius:0 8px 8px 0;'
                f'padding:11px 14px;margin-bottom:8px;">'
                f'<div style="font-size:0.82rem;font-weight:600;color:#E2E8F0;margin-bottom:3px;">'
                f'{clean_title}</div>'
                f'<div style="font-size:0.77rem;color:#64748B;">{text}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Download ──────────────────────────────────────────────────────────────
    report_text = generate_text_report(user, expenses, health, advice, pot, risk, peer)
    save_report(uid, month, income, total_e, savings, health["score"], risk["level"])

    st.download_button(
        label="Download Full Report (.txt)",
        data=report_text,
        file_name=f"SmartSave_Report_{user['name'].replace(' ','_')}_{datetime.now().strftime('%Y%m')}.txt",
        mime="text/plain",
        use_container_width=True,
    )

    with st.expander("Preview Report"):
        st.code(report_text, language=None)
