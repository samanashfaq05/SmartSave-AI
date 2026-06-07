import streamlit as st
from utils.database import save_user, get_all_users

def page_header(title, subtitle):
    st.markdown(
        f'<div style="padding-bottom:22px;border-bottom:1px solid #1E293B;margin-bottom:28px;">'
        f'<h1 style="margin:0;font-size:1.25rem;font-weight:700;color:#F8FAFC;'
        f'font-family:Inter,sans-serif;">{title}</h1>'
        f'<p style="margin:4px 0 0;font-size:0.8rem;color:#475569;">{subtitle}</p>'
        f'</div>',
        unsafe_allow_html=True
    )

def show():
    page_header("User Profile", "Set up your financial profile to receive personalised analysis")

    existing = get_all_users()

    # ── Load Existing Profile ─────────────────────────────────────────────────
    if existing:
        st.markdown(
            '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
            'letter-spacing:0.09em;margin:0 0 10px;">Load Existing Profile</p>',
            unsafe_allow_html=True
        )
        profile_options = {
            f"{u['name']}  —  PKR {u['income']:,.0f}/month  (ID {u['user_id']})": u["user_id"]
            for u in existing
        }
        profile_options["Create a new profile"] = None

        selected_label = st.selectbox(
            "Select profile",
            list(profile_options.keys()),
            label_visibility="collapsed"
        )
        selected_id = profile_options[selected_label]

        if selected_id is not None:
            if st.button("Load Profile", use_container_width=False):
                st.session_state["user_id"] = selected_id
                sel = next(u for u in existing if u["user_id"] == selected_id)
                st.success(f"Profile loaded for {sel['name']}. Navigate to Financial Dashboard.")
            return

        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ── New Profile Form ──────────────────────────────────────────────────────
    st.markdown(
        '<p style="font-size:0.68rem;font-weight:600;color:#475569;text-transform:uppercase;'
        'letter-spacing:0.09em;margin:0 0 14px;">New Profile</p>',
        unsafe_allow_html=True
    )

    with st.form("profile_form", border=False):
        st.markdown(
            '<div style="background:#1E293B;border:1px solid #334155;border-radius:12px;'
            'padding:24px 26px;">',
            unsafe_allow_html=True
        )

        c1, c2 = st.columns(2)
        with c1:
            name       = st.text_input("Full Name", placeholder="e.g. Ahmed Ali")
            occupation = st.text_input("Occupation", placeholder="e.g. Software Engineer")
            income     = st.number_input("Monthly Income (PKR)", min_value=0.0,
                                         step=1000.0, format="%.2f")
        with c2:
            age       = st.number_input("Age", min_value=16, max_value=80, value=25)
            goal_name = st.selectbox("Primary Financial Goal",
                                     ["Laptop", "Smartphone", "Car", "Education",
                                      "Emergency Fund", "Home", "Vacation", "Other"])
            goal_amt  = st.number_input("Goal Target Amount (PKR)", min_value=0.0,
                                        step=5000.0, format="%.2f")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Save Profile", use_container_width=True)

    if submitted:
        if not name or income <= 0:
            st.error("Name and monthly income are required.")
            return
        uid = save_user(name, age, occupation, income, goal_name, goal_amt)
        st.session_state["user_id"] = uid
        st.session_state["income"]  = income
        st.success(f"Profile created for {name}. Proceed to Expense Entry.")
