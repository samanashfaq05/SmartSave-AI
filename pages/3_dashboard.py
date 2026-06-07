import streamlit as st
from utils.database import get_user, get_expenses
from utils.ai_engine import (compute_health_score, detect_overspending,
                              saving_potential, generate_advice,
                              detect_risk_level, get_peer_comparison, CATEGORY_MAP)
from utils.charts import pie_chart, bar_chart, gauge_chart, savings_waterfall, category_type_bar

# ── Shared render helpers ─────────────────────────────────────────────────────
def section_label(text):
    st.markdown(
        f'<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.09em;margin:0 0 12px;">{text}</p>',
        unsafe_allow_html=True
    )

def card_open(height="auto"):
    h = f"min-height:{height};" if height != "auto" else ""
    st.markdown(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
        f'padding:20px 22px;{h}">',
        unsafe_allow_html=True
    )

def card_close():
    st.markdown('</div>', unsafe_allow_html=True)

def kpi_card(label, value, sub, value_color, border_accent=None):
    border = f"border-top: 3px solid {border_accent};" if border_accent else ""
    html = (
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
        f'padding:20px 22px;height:110px;display:flex;flex-direction:column;'
        f'justify-content:space-between;{border}">'
        f'<div style="font-size:0.68rem;font-weight:600;color:#475569;'
        f'text-transform:uppercase;letter-spacing:0.08em;">{label}</div>'
        f'<div style="font-size:1.45rem;font-weight:700;color:{value_color};'
        f'letter-spacing:-0.02em;line-height:1;">{value}</div>'
        f'<div style="font-size:0.74rem;color:#64748B;">{sub}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

def status_indicator(color_hex):
    return (
        f'<span style="display:inline-block;width:7px;height:7px;border-radius:50%;'
        f'background:{color_hex};margin-right:7px;vertical-align:middle;flex-shrink:0;"></span>'
    )

def alert_row(title, msg, severity_color):
    return (
        f'<div style="background:rgba(255,255,255,0.02);border:1px solid #334155;'
        f'border-left:3px solid {severity_color};border-radius:0 8px 8px 0;'
        f'padding:11px 14px;margin-bottom:7px;">'
        f'<div style="font-size:0.82rem;font-weight:600;color:#E2E8F0;margin-bottom:3px;'
        f'display:flex;align-items:center;">'
        f'{status_indicator(severity_color)}{title}</div>'
        f'<div style="font-size:0.77rem;color:#64748B;padding-left:14px;">{msg}</div>'
        f'</div>'
    )

def show():
    uid = st.session_state.get("user_id")
    if not uid:
        st.markdown(
            '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            'padding:48px 40px;text-align:center;margin-top:40px;">'
            '<div style="font-size:0.95rem;font-weight:600;color:#F8FAFC;margin-bottom:8px;">'
            'No Profile Loaded</div>'
            '<div style="color:#64748B;font-size:0.82rem;">Set up your profile to view your financial dashboard.</div>'
            '</div>',
            unsafe_allow_html=True
        )
        return

    user     = get_user(uid)
    expenses = get_expenses(uid)

    if not expenses:
        st.markdown(
            '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            'padding:48px 40px;text-align:center;margin-top:40px;">'
            '<div style="font-size:0.95rem;font-weight:600;color:#F8FAFC;margin-bottom:8px;">'
            'No Expense Data</div>'
            '<div style="color:#64748B;font-size:0.82rem;">'
            'Add your monthly expenses to see your full financial analysis.</div>'
            '</div>',
            unsafe_allow_html=True
        )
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

    # ── Page header ───────────────────────────────────────────────────────────
    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:space-between;'
        f'padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        f'<div>'
        f'<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        f'font-family:Inter,sans-serif;">Financial Dashboard</h1>'
        f'<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">'
        f'{user["name"]} &nbsp;&middot;&nbsp; {user["occupation"]}</p>'
        f'</div>'
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:8px;'
        f'padding:10px 16px;text-align:right;">'
        f'<div style="font-size:0.63rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.07em;margin-bottom:2px;">Health Score</div>'
        f'<div style="font-size:1.1rem;font-weight:700;color:{health["color"]};">'
        f'{health["score"]} / 100</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── KPI Row ───────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Monthly Income", f"PKR {income:,.0f}", "Gross monthly earnings",
                 "#10B981", "#10B981")
    with k2:
        kpi_card("Total Expenses", f"PKR {total_e:,.0f}",
                 f"{total_e/income*100:.1f}% of income", "#EF4444", "#EF4444")
    with k3:
        kpi_card("Net Savings", f"PKR {savings:,.0f}",
                 f"{health['savings_ratio']}% savings rate", "#2563EB", "#2563EB")
    with k4:
        kpi_card("Risk Level", risk["level"], risk["description"],
                 risk["color"], risk["color"])

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Gauge + Pie ───────────────────────────────────────────────────────────
    g1, g2 = st.columns([1, 1.5])
    with g1:
        card_open()
        section_label("Financial Health Score")
        st.plotly_chart(gauge_chart(health["score"], health["color"]),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown(
            f'<div style="text-align:center;margin-top:-6px;padding-bottom:2px;">'
            f'<span style="font-size:0.88rem;font-weight:600;color:{health["color"]};">'
            f'{health["label"]}</span></div>',
            unsafe_allow_html=True
        )
        card_close()
    with g2:
        card_open()
        section_label("Expense Distribution")
        st.plotly_chart(pie_chart(expenses), use_container_width=True,
                        config={"displayModeBar": False})
        card_close()

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Bar + Waterfall ───────────────────────────────────────────────────────
    b1, b2 = st.columns(2)
    with b1:
        card_open()
        section_label("Category Breakdown")
        st.plotly_chart(bar_chart(expenses, income), use_container_width=True,
                        config={"displayModeBar": False})
        card_close()
    with b2:
        card_open()
        section_label("Savings Waterfall")
        st.plotly_chart(savings_waterfall(income, expenses, pot["improved_saving"]),
                        use_container_width=True, config={"displayModeBar": False})
        card_close()

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Alerts + Peer ─────────────────────────────────────────────────────────
    a1, a2 = st.columns([1.4, 1])
    with a1:
        card_open()
        section_label("Overspending Alerts")
        sev_colors = {"red": "#EF4444", "orange": "#F59E0B", "green": "#10B981"}
        if alerts:
            for al in alerts:
                c = "red" if al["excess_pct"] > 15 else "orange"
                st.markdown(
                    alert_row(
                        f"{al['category']} — {al['ratio']}% of income"
                        f" (recommended {al['recommended']}%)",
                        f"PKR {al['amount']:,.0f} spent · {al['excess_pct']:.1f}% over limit",
                        sev_colors[c]
                    ),
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                alert_row("All Categories Within Limits",
                          "No overspending detected. All categories are within recommended ranges.",
                          "#10B981"),
                unsafe_allow_html=True
            )
        card_close()

    with a2:
        peer_saving = peer["peer_saving_pct"]
        your_saving = health["savings_ratio"]
        diff = your_saving - peer_saving
        diff_color = "#10B981" if diff >= 0 else "#EF4444"
        diff_label = f"+{diff:.1f}%" if diff >= 0 else f"{diff:.1f}%"
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:20px 22px;height:100%;">'
            f'<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.09em;margin:0 0 16px;">Peer Comparison</p>'
            f'<div style="margin-bottom:18px;">'
            f'<div style="font-size:0.74rem;color:#64748B;margin-bottom:5px;">Peer Average Savings Rate</div>'
            f'<div style="font-size:1.75rem;font-weight:700;color:#2563EB;line-height:1;">{peer_saving}%</div>'
            f'<div style="font-size:0.74rem;color:#64748B;margin-top:3px;">'
            f'PKR {peer["peer_saving_amount"]:,.0f} / month</div>'
            f'</div>'
            f'<div style="border-top:1px solid #334155;padding-top:16px;">'
            f'<div style="font-size:0.74rem;color:#64748B;margin-bottom:5px;">Your Savings Rate</div>'
            f'<div style="font-size:1.45rem;font-weight:700;color:#F8FAFC;line-height:1;">{your_saving}%</div>'
            f'<div style="font-size:0.8rem;font-weight:600;color:{diff_color};margin-top:5px;">'
            f'{diff_label} vs peers</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── AI Recommendations ────────────────────────────────────────────────────
    card_open()
    section_label("AI Recommendations")
    adv_cols = st.columns(2)
    sev_colors = {"red":"#EF4444","orange":"#F59E0B","blue":"#2563EB",
                  "green":"#10B981","purple":"#8B5CF6"}
    # Strip emojis from advice titles coming from ai_engine
    import re
    emoji_pattern = re.compile(
        "[\U00010000-\U0010ffff\u2600-\u26FF\u2700-\u27BF]", flags=re.UNICODE
    )
    for i, (title, text, color) in enumerate(advice):
        clean_title = emoji_pattern.sub("", title).strip().lstrip("# ").strip()
        with adv_cols[i % 2]:
            st.markdown(
                alert_row(clean_title, text, sev_colors.get(color, "#2563EB")),
                unsafe_allow_html=True
            )
    card_close()

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Spend type + Savings Potential ───────────────────────────────────────
    c1, c2 = st.columns([1, 2])
    with c1:
        card_open()
        section_label("Spending Type Mix")
        st.plotly_chart(category_type_bar(expenses), use_container_width=True,
                        config={"displayModeBar": False})
        card_close()

    with c2:
        cur_pct = min(100, pot["current_saving_pct"])
        imp_pct = min(100, pot["improved_saving_pct"])
        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:20px 22px;height:100%;">'

            f'<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
            f'letter-spacing:0.09em;margin:0 0 20px;">Saving Potential</p>'

            f'<div style="margin-bottom:20px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
            f'<span style="font-size:0.8rem;color:#94A3B8;">Current Savings Rate</span>'
            f'<span style="font-size:0.82rem;font-weight:600;color:#2563EB;">'
            f'{cur_pct:.1f}% &nbsp;&middot;&nbsp; PKR {pot["current_saving"]:,.0f}</span>'
            f'</div>'
            f'<div style="background:#334155;border-radius:99px;height:6px;">'
            f'<div style="background:#2563EB;height:6px;border-radius:99px;width:{cur_pct:.1f}%;"></div>'
            f'</div>'
            f'</div>'

            f'<div style="margin-bottom:20px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
            f'<span style="font-size:0.8rem;color:#94A3B8;">Optimised Rate (25% non-essential cut)</span>'
            f'<span style="font-size:0.82rem;font-weight:600;color:#10B981;">'
            f'{imp_pct:.1f}% &nbsp;&middot;&nbsp; PKR {pot["improved_saving"]:,.0f}</span>'
            f'</div>'
            f'<div style="background:#334155;border-radius:99px;height:6px;">'
            f'<div style="background:#10B981;height:6px;border-radius:99px;width:{imp_pct:.1f}%;"></div>'
            f'</div>'
            f'</div>'

            f'<div style="border-top:1px solid #334155;padding-top:16px;">'
            f'<div style="font-size:0.74rem;color:#64748B;">Potential Monthly Gain</div>'
            f'<div style="font-size:1.2rem;font-weight:700;color:#10B981;margin-top:3px;">'
            f'PKR {pot["possible_cut"]:,.0f}</div>'
            f'<div style="font-size:0.74rem;color:#475569;margin-top:2px;">'
            f'by reducing non-essential spending by 25%</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )
