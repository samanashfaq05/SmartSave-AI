import streamlit as st
from utils.database import get_user, save_expenses, get_expenses
from utils.ai_engine import CATEGORY_MAP

CATEGORY_LABELS = {
    "Rent":          "Housing & Rent",
    "Food":          "Food & Groceries",
    "Transport":     "Transport",
    "Shopping":      "Shopping",
    "Entertainment": "Entertainment",
    "Bills":         "Utilities & Bills",
    "Other":         "Other Expenses",
}

def show():
    st.markdown(
        '<div style="padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        '<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        'font-family:Inter,sans-serif;">Expense Entry</h1>'
        '<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">'
        'Enter your monthly spending across all categories</p>'
        '</div>',
        unsafe_allow_html=True
    )

    uid = st.session_state.get("user_id")
    if not uid:
        st.info("Please set up your user profile before entering expenses.")
        return

    user     = get_user(uid)
    income   = user["income"]
    existing = get_expenses(uid)

    # Income indicator
    st.markdown(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:10px;'
        f'padding:14px 18px;margin-bottom:24px;display:flex;align-items:center;'
        f'justify-content:space-between;">'
        f'<div>'
        f'<div style="font-size:0.68rem;color:#475569;text-transform:uppercase;'
        f'letter-spacing:0.08em;font-weight:600;margin-bottom:3px;">Monthly Income</div>'
        f'<div style="font-size:1.25rem;font-weight:700;color:#10B981;">PKR {income:,.2f}</div>'
        f'</div>'
        f'<div style="font-size:0.75rem;color:#64748B;">{user["name"]} &nbsp;&middot;&nbsp; {user["occupation"]}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Category type legend ──────────────────────────────────────────────────
    st.markdown(
        '<div style="display:flex;gap:20px;margin-bottom:18px;">'
        '<div style="display:flex;align-items:center;gap:6px;">'
        '<div style="width:10px;height:10px;border-radius:2px;background:#2563EB;"></div>'
        '<span style="font-size:0.75rem;color:#64748B;">Essential</span>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:6px;">'
        '<div style="width:10px;height:10px;border-radius:2px;background:#F59E0B;"></div>'
        '<span style="font-size:0.75rem;color:#64748B;">Non-Essential</span>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("expense_form", border=False):
        expenses = {}
        cols = st.columns(2)
        categories = list(CATEGORY_MAP.keys())

        for i, cat in enumerate(categories):
            with cols[i % 2]:
                cat_type    = CATEGORY_MAP[cat]
                badge_color = "#2563EB" if cat_type == "Essential" else "#F59E0B"
                label_text  = CATEGORY_LABELS.get(cat, cat)

                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:5px;">'
                    f'<span style="font-size:0.82rem;font-weight:600;color:#CBD5E1;">{label_text}</span>'
                    f'<span style="background:{badge_color}18;color:{badge_color};font-size:0.62rem;'
                    f'padding:1px 7px;border-radius:4px;border:1px solid {badge_color}33;'
                    f'font-weight:600;letter-spacing:0.04em;text-transform:uppercase;">{cat_type}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                val = st.number_input(
                    f"Amount for {cat}",
                    min_value=0.0, step=100.0, format="%.2f",
                    value=float(existing.get(cat, 0)),
                    label_visibility="collapsed",
                    key=f"exp_{cat}"
                )
                expenses[cat] = val
                st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        # Live totals bar
        total     = sum(expenses.values())
        remaining = income - total
        rem_color = "#10B981" if remaining >= 0 else "#EF4444"
        pct_used  = min(100, total / income * 100) if income else 0

        st.markdown(
            f'<div style="background:#1E293B;border:1px solid #334155;border-radius:10px;'
            f'padding:16px 18px;margin:16px 0 4px;">'

            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">'
            f'<span style="font-size:0.8rem;color:#94A3B8;">'
            f'Total Expenses: <strong style="color:#F8FAFC;">PKR {total:,.2f}</strong></span>'
            f'<span style="font-size:0.82rem;font-weight:600;color:{rem_color};">'
            f'Remaining: PKR {remaining:,.2f}</span>'
            f'</div>'

            f'<div style="background:#334155;border-radius:99px;height:5px;">'
            f'<div style="background:{"#10B981" if pct_used <= 80 else "#F59E0B" if pct_used <= 100 else "#EF4444"};'
            f'height:5px;border-radius:99px;width:{pct_used:.1f}%;"></div>'
            f'</div>'
            f'<div style="font-size:0.7rem;color:#475569;margin-top:6px;">'
            f'{pct_used:.1f}% of income allocated</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Save Expenses", use_container_width=True)

    if submitted:
        save_expenses(uid, expenses)
        st.session_state["expenses"] = expenses
        st.success("Expenses saved. Navigate to Financial Dashboard for your analysis.")
        st.rerun()
