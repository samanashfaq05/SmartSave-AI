import streamlit as st
from utils.database import get_user, get_expenses, save_goal, get_goals
from utils.ai_engine import saving_potential, predict_goal

GOAL_PRICES = {
    "Laptop":        150_000,
    "Smartphone":     80_000,
    "Car":         2_500_000,
    "Education":     500_000,
    "Emergency Fund":300_000,
    "Home":        8_000_000,
    "Vacation":      200_000,
    "Other":               0,
}

def urgency_color(months):
    if months is None:
        return "#EF4444"
    if months <= 12:
        return "#10B981"
    if months <= 36:
        return "#F59E0B"
    return "#EF4444"

def show():
    st.markdown(
        '<div style="padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        '<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        'font-family:Inter,sans-serif;">Goal Planner</h1>'
        '<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">'
        'Set financial targets and track your progress toward each goal</p>'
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
        st.info("Add your monthly expenses first so we can calculate goal timelines.")
        return

    income  = user["income"]
    pot     = saving_potential(income, expenses)
    monthly = pot["current_saving"]

    # ── Monthly savings banner ────────────────────────────────────────────────
    st.markdown(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:10px;'
        f'padding:14px 18px;margin-bottom:24px;display:flex;align-items:center;'
        f'justify-content:space-between;">'
        f'<div>'
        f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.08em;font-weight:600;margin-bottom:3px;">Current Monthly Savings</div>'
        f'<div style="font-size:1.25rem;font-weight:700;'
        f'color:{"#10B981" if monthly > 0 else "#EF4444"};">PKR {monthly:,.0f}</div>'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div style="font-size:0.74rem;color:#64748B;">{pot["current_saving_pct"]}% savings rate</div>'
        f'<div style="font-size:0.74rem;color:#475569;margin-top:2px;">'
        f'Optimised: PKR {pot["improved_saving"]:,.0f}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Add Goal Form ─────────────────────────────────────────────────────────
    st.markdown(
        '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        'letter-spacing:0.09em;margin:0 0 12px;">Add New Goal</p>',
        unsafe_allow_html=True
    )

    with st.form("goal_form", border=False):
        st.markdown(
            '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;padding:20px 22px;">',
            unsafe_allow_html=True
        )
        gc1, gc2, gc3 = st.columns(3)
        with gc1:
            goal_name = st.selectbox("Goal Type", list(GOAL_PRICES.keys()))
        with gc2:
            target_amount = st.number_input(
                "Target Amount (PKR)",
                min_value=0.0,
                value=float(GOAL_PRICES.get(goal_name, 0)),
                step=5000.0, format="%.2f"
            )
        with gc3:
            current_saved = st.number_input(
                "Already Saved (PKR)",
                min_value=0.0, step=1000.0, format="%.2f"
            )
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        add_goal = st.form_submit_button("Add Goal", use_container_width=True)

    if add_goal:
        save_goal(uid, goal_name, target_amount, current_saved)
        st.success(f"Goal '{goal_name}' saved.")
        st.rerun()

    # ── Goal Cards ────────────────────────────────────────────────────────────
    goals = get_goals(uid)
    if not goals:
        st.markdown(
            '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            'padding:36px;text-align:center;margin-top:16px;">'
            '<div style="color:#64748B;font-size:0.875rem;">No goals added yet.</div>'
            '</div>',
            unsafe_allow_html=True
        )
        return

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown(
        '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        'letter-spacing:0.09em;margin:0 0 14px;">Your Goals</p>',
        unsafe_allow_html=True
    )

    for g in goals:
        remaining = max(0, g["target_amount"] - g["current_savings"])
        pred      = predict_goal(remaining, monthly, g["goal_name"])
        progress  = min(100, (g["current_savings"] / g["target_amount"] * 100)
                        if g["target_amount"] else 0)
        months    = pred.get("months")
        u_color   = urgency_color(months)
        urgency   = pred.get("urgency", "—")

        # Time estimate row
        if pred["feasible"] and months:
            eta_text = f"{round(months)} months &nbsp;&middot;&nbsp; {pred['years']:.1f} years"
        else:
            eta_text = "Insufficient savings rate"

        # Progress bar color
        bar_color = "#10B981" if progress >= 75 else "#2563EB" if progress >= 30 else "#F59E0B"

        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            f'padding:22px 24px;margin-bottom:14px;">'

            # Header row
            f'<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:18px;">'
            f'<div>'
            f'<div style="font-size:0.95rem;font-weight:700;color:#F8FAFC;">{g["goal_name"]}</div>'
            f'<div style="font-size:0.75rem;color:#64748B;margin-top:4px;">'
            f'Target: PKR {g["target_amount"]:,.0f} &nbsp;&middot;&nbsp; '
            f'Saved: PKR {g["current_savings"]:,.0f} &nbsp;&middot;&nbsp; '
            f'Remaining: PKR {remaining:,.0f}</div>'
            f'</div>'
            f'<div style="text-align:right;">'
            f'<div style="font-size:0.72rem;font-weight:600;color:{u_color};'
            f'text-transform:uppercase;letter-spacing:0.06em;">{urgency}</div>'
            f'<div style="font-size:0.72rem;color:#64748B;margin-top:3px;">{eta_text}</div>'
            f'</div>'
            f'</div>'

            # Progress bar
            f'<div style="background:#334155;border-radius:99px;height:7px;margin-bottom:9px;">'
            f'<div style="background:{bar_color};height:7px;border-radius:99px;width:{progress:.1f}%;"></div>'
            f'</div>'

            # Footer row
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<span style="font-size:0.72rem;color:#475569;">{progress:.1f}% complete</span>'
            + (
                f'<span style="font-size:0.72rem;color:#10B981;">'
                f'Boosted estimate: {pred.get("boosted_months", "—")} months '
                f'(+25% savings rate)</span>'
                if pred["feasible"] else
                f'<span style="font-size:0.72rem;color:#EF4444;">{pred["message"]}</span>'
            ) +
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )
