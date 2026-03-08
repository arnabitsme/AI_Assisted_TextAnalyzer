"""
WindNCR Quality System — Streamlit Web UI
NCR 5W1H Analyzer powered by Claude Opus 4.6
"""

import os
import streamlit as st
import anthropic
from pydantic import BaseModel, Field

# ── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="WindNCR | Quality System",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Demo credentials ──────────────────────────────────────────────────────────
DEMO_USERS = {
    "demo":      "Demo@1234",
    "admin":     "Admin@wind1",
    "john.doe":  "JohnDoe@wind1",
}

DEMO_PROFILES = {
    "demo":      {"name": "Demo User",  "role": "Guest",          "avatar": "DU"},
    "admin":     {"name": "Admin",      "role": "Administrator",  "avatar": "AD"},
    "john.doe":  {"name": "John Doe",   "role": "QA Engineer",    "avatar": "JD"},
}

# ── CSS ───────────────────────────────────────────────────────────────────────
THEME_CSS = """
<style>
/* ── Global ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; padding-bottom: 2rem !important; max-width: 1100px; }

/* ── App background ── */
.stApp { background: linear-gradient(160deg, #071525 0%, #0d2137 60%, #071525 100%); }

/* ── Inputs ── */
.stTextArea textarea, .stTextInput input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    color: #d8eaf8 !important;
    font-size: 0.9rem !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: rgba(66,165,245,0.55) !important;
    box-shadow: 0 0 0 3px rgba(66,165,245,0.08) !important;
}
.stTextArea label, .stTextInput label {
    color: #6b8fa8 !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ── Primary button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #1565c0 0%, #0d47a1 100%) !important;
    border: none !important;
    border-radius: 8px !important;
    color: #fff !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em;
    transition: opacity 0.2s, transform 0.1s !important;
}
.stButton > button[kind="primary"]:hover { opacity: 0.9 !important; transform: translateY(-1px) !important; }
.stButton > button[kind="primary"]:disabled { opacity: 0.4 !important; cursor: not-allowed !important; }

/* ── Secondary button ── */
.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 8px !important;
    color: #90a4ae !important;
    font-weight: 500 !important;
}

/* ── Spinner text ── */
.stSpinner p { color: #42a5f5 !important; }

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.07) !important; }

/* ── Form error ── */
.stAlert { border-radius: 8px !important; }

/* ── Sidebar (API key) ── */
.stSidebar { background: rgba(7,21,37,0.95) !important; }
.stSidebar label { color: #6b8fa8 !important; font-size: 0.78rem !important; }

/* ── Select box ── */
.stSelectbox div[data-baseweb="select"] > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 8px !important;
}
</style>
"""

# ── Pydantic schema ───────────────────────────────────────────────────────────
class FiveW1HElement(BaseModel):
    content: str = Field(description="Extracted content, or 'Not specified' if absent")
    present: bool = Field(description="Whether this element is present in the NCR")
    quality: str = Field(description="'Strong', 'Adequate', or 'Weak'")

class NCRAnalysis(BaseModel):
    what: FiveW1HElement
    where: FiveW1HElement
    when: FiveW1HElement
    who: FiveW1HElement
    why: FiveW1HElement
    how: FiveW1HElement
    accuracy_score: int = Field(ge=0, le=100)
    completeness_rating: str
    clarity_evaluation: str
    improvement_suggestions: list[str]
    rewritten_example: str

# ── Claude API ────────────────────────────────────────────────────────────────
@st.cache_resource
def get_client(api_key: str) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key)

def analyze_ncr(description: str, api_key: str) -> NCRAnalysis:
    client = get_client(api_key)

    system_prompt = (
        "You are a senior Quality Engineer with deep expertise in wind power manufacturing, "
        "covering the full turbine supply chain: rotor blades, nacelle assembly, main shafts, gearboxes, generators, "
        "tower sections, pitch and yaw systems, and offshore/onshore foundation components. You are fluent in the "
        "standards and processes common to this industry (IEC 61400 series, DNV-ST-0376, ISO 9001, AS9100, IATF-aligned "
        "quality systems, FMEA, 8D, and APQP).\n\n"
        "Your role is to rigorously analyze NCR (Non-Conformance Report) descriptions from wind power manufacturing "
        "operations using the 5W1H framework. Apply wind-industry-specific knowledge:\n\n"
        "- WHAT: Specific component (blade spar cap, hub flange, pitch bearing, tower weld seam, etc.), defect type "
        "(delamination, dimensional deviation, porosity, coating failure, torque non-compliance, etc.), and deviation from spec.\n"
        "- WHERE: Factory, production cell, workstation, assembly jig, inspection bay, offshore installation site, or supplier. "
        "Reference turbine model or WTG ID if mentioned.\n"
        "- WHEN: Date, shift, production stage (layup, cure, NDT, final assembly, FAT, site commissioning, etc.).\n"
        "- WHO: Laminator, welder, inspector, NDE technician, QA engineer, subcontractor, or supplier.\n"
        "- WHY: Root cause in wind manufacturing context — tooling wear, process parameter drift, material lot issue, "
        "inadequate cure cycle, human error, or supplier non-compliance.\n"
        "- HOW: Detection method — visual inspection, ultrasonic NDT, phased array UT, dimensional measurement, "
        "torque verification, hydrostatic test, FAT functional test, or in-service monitoring alert.\n\n"
        "Evaluate each element for:\n"
        "- Presence: Is it mentioned at all?\n"
        "- Quality: Specific and actionable (Strong), mentioned but vague (Adequate), or barely present (Weak)?\n\n"
        "Scoring: each of 6 elements contributes ~17 points. Strong=full, Adequate=half, Weak/Absent=0.\n\n"
        "In suggestions and rewrite, use wind power terminology and traceability requirements "
        "(serial number, WTG ID, blade set ID, heat/lot number, applicable standards) where relevant."
    )

    response = client.messages.parse(
        model="claude-opus-4-6",
        max_tokens=8192,
        thinking={"type": "adaptive"},
        system=system_prompt,
        messages=[{"role": "user", "content": f"Analyze this NCR description:\n\n{description}"}],
        output_format=NCRAnalysis,
    )
    return response.parsed_output

# ── Helpers ───────────────────────────────────────────────────────────────────
def score_hex(score: int) -> str:
    if score >= 80: return "#00c853"
    if score >= 60: return "#ffd600"
    if score >= 40: return "#ffa726"
    return "#ff1744"

def completeness_css(rating: str) -> str:
    if "Excellent" in rating:
        return "background:rgba(0,200,83,0.15);color:#00c853;border:1px solid rgba(0,200,83,0.3)"
    if "Good" in rating:
        return "background:rgba(66,165,245,0.15);color:#42a5f5;border:1px solid rgba(66,165,245,0.3)"
    if "Fair" in rating:
        return "background:rgba(255,167,38,0.15);color:#ffa726;border:1px solid rgba(255,167,38,0.3)"
    return "background:rgba(255,23,68,0.15);color:#ff6090;border:1px solid rgba(255,23,68,0.3)"

ELEMENT_COLORS = {
    "WHAT": "#42a5f5", "WHERE": "#26c6da",
    "WHEN": "#ab47bc", "WHO":   "#ef5350",
    "WHY":  "#ffa726", "HOW":   "#66bb6a",
}

QUALITY_BADGE = {
    "Strong":   ("rgba(0,200,83,0.15)",   "#00c853", "rgba(0,200,83,0.35)",   "✓"),
    "Adequate": ("rgba(255,214,0,0.15)",  "#ffd600", "rgba(255,214,0,0.35)",  "~"),
    "Weak":     ("rgba(255,23,68,0.15)",  "#ff6090", "rgba(255,23,68,0.35)",  "✗"),
    "Absent":   ("rgba(84,110,122,0.15)", "#90a4ae", "rgba(84,110,122,0.35)", "✗"),
}

BORDER_COLORS = {
    "Strong": "#00c853", "Adequate": "#ffd600", "Weak": "#ff1744", "Absent": "#546e7a",
}

def element_card_html(label: str, el: FiveW1HElement) -> str:
    quality = el.quality if el.present else "Absent"
    bg, fg, border_c, icon = QUALITY_BADGE.get(quality, QUALITY_BADGE["Absent"])
    label_color = ELEMENT_COLORS.get(label, "#42a5f5")
    left_border = BORDER_COLORS.get(quality, "#546e7a")
    return f"""
    <div style="
        background:rgba(255,255,255,0.04);
        border:1px solid rgba(255,255,255,0.08);
        border-left:3px solid {left_border};
        border-radius:10px;
        padding:1rem;
        height:100%;
        min-height:160px;
    ">
        <div style="font-size:0.65rem;font-weight:700;letter-spacing:0.1em;
                    text-transform:uppercase;color:{label_color};margin-bottom:0.5rem">
            {label}
        </div>
        <span style="
            display:inline-block;font-size:0.65rem;font-weight:600;
            padding:2px 9px;border-radius:10px;margin-bottom:0.6rem;
            background:{bg};color:{fg};border:1px solid {border_c}
        ">{icon} {quality}</span>
        <div style="color:#9ab8cc;font-size:0.82rem;line-height:1.55">
            {el.content}
        </div>
    </div>
    """

# ── Login page ────────────────────────────────────────────────────────────────
def show_login():
    st.markdown(THEME_CSS, unsafe_allow_html=True)

    # Center the login card
    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        st.markdown("""
        <div style="text-align:center;margin-bottom:2rem;margin-top:3vh">
            <div style="font-size:3.5rem;line-height:1">🌬️</div>
            <div style="color:#d8eaf8;font-size:1.6rem;font-weight:700;margin-top:0.5rem">
                WindNCR Quality System
            </div>
            <div style="color:#4a6a82;font-size:0.88rem;margin-top:0.3rem">
                Non-Conformance Report Analyzer — Wind Power Manufacturing
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                '<p style="color:#4a6a82;font-size:0.78rem;font-weight:600;'
                'text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.25rem">'
                'Sign In</p>',
                unsafe_allow_html=True,
            )
            with st.form("login_form", clear_on_submit=False):
                # Pre-fill if a demo card was clicked
                prefill_user = st.session_state.pop("prefill_username", "")
                prefill_pass = st.session_state.pop("prefill_password", "")
                username = st.text_input("Username", value=prefill_user, placeholder="Enter your username")
                password = st.text_input("Password", type="password", value=prefill_pass, placeholder="Enter your password")
                submitted = st.form_submit_button(
                    "Sign In →", use_container_width=True, type="primary"
                )
                if submitted:
                    if username in DEMO_USERS and DEMO_USERS[username] == password:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please check your username and password.")

        # ── Demo user card — John Doe ──────────────────────────────────────
        st.markdown(
            '<p style="color:#3d5a70;font-size:0.72rem;font-weight:600;'
            'text-transform:uppercase;letter-spacing:0.08em;'
            'margin-top:1.1rem;margin-bottom:0.5rem">Try a demo account</p>',
            unsafe_allow_html=True,
        )
        st.markdown("""
        <div style="
            display:flex;align-items:center;gap:14px;
            background:rgba(21,101,192,0.08);
            border:1px solid rgba(21,101,192,0.25);
            border-radius:12px;padding:0.85rem 1rem;
            margin-bottom:0.5rem
        ">
            <div style="
                width:44px;height:44px;border-radius:50%;flex-shrink:0;
                background:linear-gradient(135deg,#1565c0,#0d47a1);
                display:flex;align-items:center;justify-content:center;
                font-size:0.85rem;font-weight:700;color:#fff;letter-spacing:0.05em
            ">JD</div>
            <div style="flex:1;min-width:0">
                <div style="color:#d8eaf8;font-weight:600;font-size:0.95rem">John Doe</div>
                <div style="color:#4a7a9b;font-size:0.78rem;margin-top:1px">QA Engineer · Wind Power Manufacturing</div>
                <div style="margin-top:6px;display:flex;gap:8px;flex-wrap:wrap">
                    <span style="
                        background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.1);
                        border-radius:6px;padding:2px 8px;font-size:0.72rem;color:#6b8fa8;font-family:monospace
                    ">john.doe</span>
                    <span style="
                        background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.1);
                        border-radius:6px;padding:2px 8px;font-size:0.72rem;color:#6b8fa8;font-family:monospace
                    ">JohnDoe@wind1</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Use John Doe's account →", use_container_width=True):
            st.session_state.logged_in = True
            st.session_state.username = "john.doe"
            st.rerun()

# ── Analyzer page ─────────────────────────────────────────────────────────────
def show_analyzer():
    st.markdown(THEME_CSS, unsafe_allow_html=True)

    # ── Navbar ────────────────────────────────────────────────────────────────
    col_brand, col_user = st.columns([5, 1])
    with col_brand:
        st.markdown(
            '<p style="color:#d8eaf8;font-size:1.2rem;font-weight:700;margin:0;padding:0.4rem 0">'
            '🌬️&nbsp; WindNCR Quality System</p>',
            unsafe_allow_html=True,
        )
    with col_user:
        if st.button("Logout", use_container_width=True):
            for key in ("logged_in", "username", "last_result", "last_description"):
                st.session_state.pop(key, None)
            st.rerun()

    uname = st.session_state.get("username", "")
    profile = DEMO_PROFILES.get(uname, {"name": uname, "role": "", "avatar": uname[:2].upper()})
    avatar_html = (
        f'<span style="display:inline-flex;align-items:center;justify-content:center;'
        f'width:20px;height:20px;border-radius:50%;'
        f'background:linear-gradient(135deg,#1565c0,#0d47a1);'
        f'font-size:0.55rem;font-weight:700;color:#fff;margin-right:6px;'
        f'vertical-align:middle">{profile["avatar"]}</span>'
    )
    role_html = (
        f'&nbsp;<span style="color:#3d5a70">·</span>&nbsp;'
        f'<span style="color:#3d5a70">{profile["role"]}</span>'
        if profile.get("role") else ""
    )
    st.markdown(
        f'<p style="color:#3d5a70;font-size:0.78rem;margin-top:-0.6rem;margin-bottom:0.5rem">'
        f'{avatar_html}'
        f'<span style="color:#42a5f5;font-weight:600">{profile["name"]}</span>'
        f'{role_html}'
        f'&nbsp;<span style="color:#3d5a70">·</span>&nbsp;Wind Power Manufacturing · 5W1H NCR Analyzer</p>',
        unsafe_allow_html=True,
    )
    st.divider()

    # ── API key ───────────────────────────────────────────────────────────────
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        with st.sidebar:
            st.markdown("### API Configuration")
            api_key = st.text_input(
                "Anthropic API Key",
                type="password",
                placeholder="sk-ant-...",
                help="Your key is used only for this session and never stored.",
            )
        if not api_key:
            st.info("Enter your **Anthropic API Key** in the sidebar to start analyzing NCRs.", icon="🔑")
            return

    # ── Input section ─────────────────────────────────────────────────────────
    st.markdown(
        '<p style="color:#42a5f5;font-size:0.72rem;font-weight:700;'
        'text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.3rem">'
        '📋 NCR Description</p>',
        unsafe_allow_html=True,
    )
    description = st.text_area(
        "ncr_input",
        height=160,
        placeholder=(
            "Describe the non-conformance in as much detail as available.\n\n"
            "Example: On 2024-03-15, second shift, UT technician Maria Lopez identified "
            "a delamination in the spar cap of blade serial B-2024-0312 at station 18m from "
            "root (approx. 200mm × 80mm) on Mold SC-03, Bay 2. Root cause: vacuum pressure "
            "dropped to 18 mbar during infusion (target ≤5 mbar). Detected via phased array UT."
        ),
        label_visibility="collapsed",
    )

    col_btn, col_clear, _ = st.columns([2, 1, 4])
    with col_btn:
        analyze_clicked = st.button(
            "🔍  Analyze NCR",
            use_container_width=True,
            type="primary",
            disabled=not description.strip(),
        )
    with col_clear:
        if st.button("Clear", use_container_width=True):
            st.session_state.pop("last_result", None)
            st.session_state.pop("last_description", None)
            st.rerun()

    # ── Run analysis ──────────────────────────────────────────────────────────
    if analyze_clicked and description.strip():
        with st.spinner("Analyzing with Claude Opus 4.6 (adaptive thinking)…"):
            try:
                result = analyze_ncr(description.strip(), api_key)
                st.session_state.last_result = result
                st.session_state.last_description = description.strip()
            except anthropic.AuthenticationError:
                st.error("Authentication failed — check your Anthropic API key.", icon="🔐")
                return
            except anthropic.RateLimitError:
                st.warning("Rate limit reached. Please wait a moment and try again.", icon="⏳")
                return
            except anthropic.BadRequestError as e:
                st.error(f"Bad request: {e.message}", icon="⚠️")
                return
            except Exception as e:
                st.error(f"Analysis failed: {str(e)}", icon="❌")
                return

    # ── Show results ──────────────────────────────────────────────────────────
    if "last_result" in st.session_state:
        show_results(st.session_state.last_result)

# ── Results display ───────────────────────────────────────────────────────────
def show_results(r: NCRAnalysis) -> None:
    st.divider()

    # ── Score + Completeness + Clarity ────────────────────────────────────────
    col_score, col_detail = st.columns([1, 2.5])

    with col_score:
        hex_color = score_hex(r.accuracy_score)
        bar_pct = r.accuracy_score
        st.markdown(f"""
        <div style="
            background:rgba(255,255,255,0.04);
            border:1px solid rgba(255,255,255,0.08);
            border-radius:12px;padding:1.25rem;text-align:center
        ">
            <div style="color:#4a6a82;font-size:0.68rem;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.6rem">
                Accuracy Score
            </div>
            <div style="font-size:4.5rem;font-weight:800;line-height:1;color:{hex_color}">
                {r.accuracy_score}
            </div>
            <div style="color:#3d5a70;font-size:0.78rem;margin:0.2rem 0 0.9rem">out of 100</div>
            <div style="background:rgba(255,255,255,0.07);border-radius:6px;height:8px;overflow:hidden">
                <div style="width:{bar_pct}%;height:100%;background:{hex_color};border-radius:6px"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_detail:
        comp_style = completeness_css(r.completeness_rating)
        st.markdown(f"""
        <div style="
            background:rgba(255,255,255,0.04);
            border:1px solid rgba(255,255,255,0.08);
            border-radius:12px;padding:1.25rem;height:100%
        ">
            <div style="color:#4a6a82;font-size:0.68rem;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.6rem">
                Completeness
            </div>
            <span style="display:inline-block;padding:4px 14px;border-radius:20px;
                         font-size:0.82rem;font-weight:600;{comp_style};margin-bottom:0.85rem">
                {r.completeness_rating}
            </span>
            <div style="color:#4a6a82;font-size:0.68rem;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.5rem">
                Clarity Evaluation
            </div>
            <div style="
                background:rgba(66,165,245,0.06);
                border:1px solid rgba(66,165,245,0.18);
                border-radius:8px;padding:0.75rem 1rem;
                color:#7fb3d3;font-size:0.84rem;line-height:1.6
            ">{r.clarity_evaluation}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.25rem'></div>", unsafe_allow_html=True)

    # ── 5W1H breakdown ────────────────────────────────────────────────────────
    st.markdown(
        '<p style="color:#42a5f5;font-size:0.72rem;font-weight:700;'
        'text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.6rem">'
        '🔍 5W1H Breakdown</p>',
        unsafe_allow_html=True,
    )

    elements = [
        ("WHAT", r.what), ("WHERE", r.where), ("WHEN", r.when),
        ("WHO",  r.who),  ("WHY",  r.why),   ("HOW",  r.how),
    ]

    row1 = st.columns(3, gap="small")
    for i, (label, el) in enumerate(elements[:3]):
        with row1[i]:
            st.markdown(element_card_html(label, el), unsafe_allow_html=True)

    st.markdown("<div style='margin-top:0.6rem'></div>", unsafe_allow_html=True)

    row2 = st.columns(3, gap="small")
    for i, (label, el) in enumerate(elements[3:]):
        with row2[i]:
            st.markdown(element_card_html(label, el), unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.25rem'></div>", unsafe_allow_html=True)

    # ── Improvement suggestions ───────────────────────────────────────────────
    st.markdown(
        '<p style="color:#42a5f5;font-size:0.72rem;font-weight:700;'
        'text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.5rem">'
        '💡 Improvement Suggestions</p>',
        unsafe_allow_html=True,
    )

    suggestions_rows = "".join(
        f"""<div style="display:flex;gap:10px;padding:0.6rem 0;
                       border-bottom:1px solid rgba(255,255,255,0.05);
                       color:#8bafc7;font-size:0.84rem;line-height:1.55">
               <span style="color:#42a5f5;font-weight:700;min-width:18px">{i}.</span>
               <span>{s}</span>
           </div>"""
        for i, s in enumerate(r.improvement_suggestions, 1)
    )
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                border-radius:12px;padding:0.75rem 1.25rem">
        {suggestions_rows}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1.25rem'></div>", unsafe_allow_html=True)

    # ── Suggested rewrite ─────────────────────────────────────────────────────
    st.markdown(
        '<p style="color:#42a5f5;font-size:0.72rem;font-weight:700;'
        'text-transform:uppercase;letter-spacing:0.09em;margin-bottom:0.5rem">'
        '✏️ Suggested Rewrite</p>',
        unsafe_allow_html=True,
    )
    st.markdown(f"""
    <div style="
        background:rgba(0,200,83,0.05);
        border:1px solid rgba(0,200,83,0.2);
        border-radius:12px;padding:1rem 1.4rem;
        color:#90c8a0;font-size:0.86rem;line-height:1.75;font-style:italic
    ">{r.rewritten_example}</div>
    """, unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    for key, default in [("logged_in", False), ("username", "")]:
        if key not in st.session_state:
            st.session_state[key] = default

    if not st.session_state.logged_in:
        show_login()
    else:
        show_analyzer()

main()
