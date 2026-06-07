import streamlit as st
from utils.database import init_database

st.set_page_config(
    page_title="SmartSave AI",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300;0,14..32,400;0,14..32,500;0,14..32,600;0,14..32,700;0,14..32,800&display=swap');

html, body, [class*="css"], .stApp {
    background-color: #0F172A !important;
    color: #F8FAFC !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-size: 14px;
}

/* Hide all Streamlit default chrome */
[data-testid="stSidebarNavItems"],
[data-testid="stSidebarNavSeparator"],
[data-testid="stSidebarNav"],
header[data-testid="stHeader"],
#MainMenu, footer, .stDeployButton,
[data-testid="collapsedControl"],
.stAppDeployButton { display: none !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #1E293B !important;
    border-right: 1px solid #334155 !important;
    padding: 0 !important;
    min-width: 230px !important;
    max-width: 230px !important;
}
section[data-testid="stSidebar"] > div:first-child {
    padding: 0 !important;
}

/* Main content padding */
.main .block-container {
    padding: 32px 36px 48px !important;
    max-width: 1280px !important;
}

/* Buttons */
.stButton > button {
    background: #2563EB !important;
    color: #fff !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.55rem 1.25rem !important;
    transition: background 0.15s, box-shadow 0.15s !important;
    letter-spacing: 0.01em !important;
    font-family: 'Inter', sans-serif !important;
    height: auto !important;
    line-height: 1.5 !important;
}
.stButton > button:hover {
    background: #1D4ED8 !important;
    box-shadow: 0 4px 12px rgba(37,99,235,0.3) !important;
}
.stButton > button:active { background: #1E40AF !important; }

/* Remove focus artifacts (important fix) */
.stButton > button:focus,
.stButton > button:focus-visible {
    outline: none !important;
    box-shadow: none !important;
}

/* Download button */
.stDownloadButton > button {
    background: #10B981 !important;
    color: #fff !important;
    font-weight: 600 !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
}
.stDownloadButton > button:hover { background: #059669 !important; }

/* Inputs */
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input {
    background: #0F172A !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #F8FAFC !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.875rem !important;
    padding: 8px 12px !important;
}
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stTextInput"] input:focus {
    border-color: #2563EB !important;
    box-shadow: 0 0 0 2px rgba(37,99,235,0.15) !important;
    outline: none !important;
}

/* Selectbox */
div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div {
    background: #0F172A !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #F8FAFC !important;
}

/* Form */
.stForm, [data-testid="stForm"] {
    background: #1E293B !important;
    border: 1px solid #334155 !important;
    border-radius: 12px !important;
    padding: 24px !important;
}

/* Labels */
label, .stSelectbox label, .stNumberInput label, .stTextInput label {
    color: #94A3B8 !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}

/* Alerts */
.stAlert { border-radius: 8px !important; font-size: 0.875rem !important; }

/* Expander */
.stExpander {
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
    background: #1E293B !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0F172A; }
::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #475569; }

/* Nav buttons */
.nav-btn > button {
    background: transparent !important;
    color: #94A3B8 !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.8rem !important;
    border-radius: 7px !important;
    padding: 7px 12px !important;
    width: 100% !important;
    box-shadow: none !important;
    justify-content: flex-start !important;
}
.nav-btn > button:hover {
    background: #334155 !important;
    color: #E2E8F0 !important;
}
.nav-btn-active > button {
    background: rgba(37,99,235,0.12) !important;
    color: #93C5FD !important;
    font-weight: 600 !important;
}

/* Table styling */
.data-table { border-collapse: collapse; width: 100%; }
.data-table th {
    background: #0F172A;
    color: #64748B;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    padding: 10px 14px;
    text-align: left;
    border-bottom: 1px solid #334155;
}
.data-table td {
    padding: 11px 14px;
    color: #CBD5E1;
    font-size: 0.875rem;
    border-bottom: 1px solid #1E293B;
}
.data-table tr:hover td { background: rgba(255,255,255,0.02); }
</style>
"""

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
init_database()

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "page" not in st.session_state:
    st.session_state["page"] = "dashboard"

NAV_ITEMS = [
    ("dashboard",  "Financial Dashboard"),
    ("profile",    "User Profile"),
    ("expenses",   "Expense Entry"),
    ("goals",      "Goal Planner"),
    ("report",     "Financial Report"),
    ("insights",   "Insights"),
]

with st.sidebar:
    st.markdown("""
    <div style="padding:20px 18px 16px;border-bottom:1px solid #334155;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:30px;height:30px;background:#2563EB;border-radius:7px;
                        display:flex;align-items:center;justify-content:center;
                        font-size:13px;font-weight:800;color:#fff;">SA</div>
            <div>
                <div style="font-weight:700;font-size:0.88rem;color:#F8FAFC;">SmartSave AI</div>
                <div style="font-size:0.65rem;color:#475569;text-transform:uppercase;">Finance Advisor</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state["user_id"]:
        st.markdown(f"""
        <div style="margin:10px 12px;background:rgba(16,185,129,0.07);
                    border:1px solid rgba(16,185,129,0.18);border-radius:7px;
                    padding:8px 11px;">
            <div style="font-size:0.63rem;color:#475569;">Active Session</div>
            <div style="font-size:0.78rem;color:#10B981;font-weight:600;">
                Profile #{st.session_state['user_id']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='padding:14px 18px 5px;'><div style='font-size:0.62rem;color:#334155;'>Menu</div></div>", unsafe_allow_html=True)

    for key, label in NAV_ITEMS:
        css_class = "nav-btn-active" if st.session_state["page"] == key else "nav-btn"
        st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)

        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state["page"] = key
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

# Pages
page = st.session_state.get("page", "dashboard")

if page == "dashboard":
    from pages import dashboard_page; dashboard_page.show()
elif page == "profile":
    from pages import profile_page; profile_page.show()
elif page == "expenses":
    from pages import expenses_page; expenses_page.show()
elif page == "goals":
    from pages import goals_page; goals_page.show()
elif page == "report":
    from pages import report_page; report_page.show()
elif page == "insights":
    from pages import insights_page; insights_page.show()