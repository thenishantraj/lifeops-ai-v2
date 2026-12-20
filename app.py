import json
from datetime import datetime, timedelta
from typing import Any, Dict, List

import streamlit as st

from crew_setup import LifeOpsCrew
from database import LifeOpsDatabase
from utils import (
    calculate_days_until,
    create_finance_chart,
    create_health_chart,
    create_insight_card,
    create_study_schedule,
    generate_otp,
    get_professional_styles,
    load_env,
    send_otp_email,
)

# Page configuration
st.set_page_config(
    page_title="LifeOps AI v2.0 | Autonomous Personal Operations",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load environment / secrets & adaptive Light/Dark styles
load_env()
st.markdown(get_professional_styles(), unsafe_allow_html=True)

# Initialize database
db = LifeOpsDatabase()


def initialize_session_state() -> None:
    """Initialize all required session state keys cleanly."""
    defaults: Dict[str, Any] = {
        "authenticated": False,
        "user": None,
        "current_page": "Dashboard",
        "show_auth_modal": False,
        "analysis_results": None,
        # Sign-up OTP state
        "signup_otp_code": None,
        "signup_otp_email": None,
        "signup_otp_name": None,
        "signup_otp_expires": None,
        "signup_otp_attempts": 0,
        # Forgot-password OTP state
        "reset_stage": 1,
        "reset_email": None,
        "reset_otp_code": None,
        "reset_otp_expires": None,
        "reset_otp_attempts": 0,
        # Interactive demo/session logs for visitors & quick telemetry
        "health_logs": [
            {"date": (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"), "sleep_hours": 6.5, "energy_level": 6, "stress_level": 6},
            {"date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"), "sleep_hours": 7.0, "energy_level": 7, "stress_level": 5},
            {"date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"), "sleep_hours": 7.5, "energy_level": 8, "stress_level": 4},
            {"date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"), "sleep_hours": 6.8, "energy_level": 7, "stress_level": 5},
            {"date": datetime.now().strftime("%Y-%m-%d"), "sleep_hours": 7.2, "energy_level": 8, "stress_level": 4},
        ],
        "demo_transactions": [
            {"category": "Housing & Utilities", "amount": 9500, "type": "expense"},
            {"category": "Food & Dining", "amount": 4200, "type": "expense"},
            {"category": "Learning & Cloud", "amount": 1800, "type": "expense"},
            {"category": "Transport", "amount": 1500, "type": "expense"},
        ],
        "demo_budgets": [
            {"category": "Housing", "monthly_limit": 10000, "current_spent": 9500},
            {"category": "Food", "monthly_limit": 5000, "current_spent": 4200},
            {"category": "Learning", "monthly_limit": 2500, "current_spent": 1800},
            {"category": "Transport", "monthly_limit": 2000, "current_spent": 1500},
        ],
        "study_goals": [
            {"title": "System Design & FastAPI", "progress": 78},
            {"title": "DSA & Interview Prep", "progress": 65},
            {"title": "AI Agents & LLM Ops", "progress": 85},
        ],
        "monthly_budget": 25000.0,
        "current_expenses": 17000.0,
        "exam_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
        "daily_study_hours": 3.5,
        "exercise_frequency": "4x/week",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def navigate_to(page_name: str, require_auth: bool = False) -> None:
    """Navigate cleanly to a page; if protected and unauthenticated, prompt auth."""
    if require_auth and not st.session_state.authenticated:
        st.session_state.show_auth_modal = True
        st.session_state.current_page = "Sign In / OTP"
    else:
        st.session_state.show_auth_modal = False
        st.session_state.current_page = page_name
    st.rerun()


def logout() -> None:
    """Log out current user and return to Dashboard-First landing."""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.analysis_results = None
    st.session_state.current_page = "Dashboard"
    st.rerun()


def _reset_signup_otp_state() -> None:
    st.session_state.signup_otp_code = None
    st.session_state.signup_otp_email = None
    st.session_state.signup_otp_name = None
    st.session_state.signup_otp_expires = None
    st.session_state.signup_otp_attempts = 0


def _reset_forgot_otp_state() -> None:
    st.session_state.reset_stage = 1
    st.session_state.reset_email = None
    st.session_state.reset_otp_code = None
    st.session_state.reset_otp_expires = None
    st.session_state.reset_otp_attempts = 0


def render_auth_page() -> None:
    """Render Sign In, Real Email OTP Sign Up, and 3-Step Forgot Password OTP flows."""
    st.markdown(
        """
        <div class="lifeops-hero">
            <span class="lifeops-hero-badge">🔐 SECURE PERSONAL VAULT</span>
            <h1>Sign In or Verify Your Email with OTP</h1>
            <p>Unlock persistent SQLite storage for your Health Vault, Finance Hub, Study Center, Notes, and AI Action Plans.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("← Back to Public Dashboard"):
        navigate_to("Dashboard")

    tab_login, tab_signup, tab_forgot = st.tabs(
        ["🔑 Sign In", "✉️ Create Account (Email OTP)", "🔄 Forgot Password (OTP)"]
    )

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign In to LifeOps AI", type="primary", use_container_width=True)

            if submitted:
                if not email.strip() or not password:
                    st.error("Please enter both email and password.")
                else:
                    user = db.authenticate_user(email.strip(), password)
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.current_page = "Dashboard"
                        st.success(f"Welcome back, {user.get('name') or user['email']}!")
                        st.rerun()
                    elif db.email_exists(email.strip()) and not db.is_email_verified(email.strip()):
                        st.warning("Your email is registered but not verified yet. Please complete OTP verification in Create Account.")
                    else:
                        st.error("Invalid email or password.")

    with tab_signup:
        if st.session_state.signup_otp_code is None:
            st.markdown("#### Step 1: Enter Account Details")
            with st.form("signup_step1_form"):
                name = st.text_input("Full Name", placeholder="Nishant Raj")
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Password (min 6 characters)", type="password")
                confirm = st.text_input("Confirm Password", type="password")
                submit_s1 = st.form_submit_button("Send Verification OTP ✉️", type="primary", use_container_width=True)

                if submit_s1:
                    clean_email = email.lower().strip()
                    if not name.strip() or not clean_email or "@" not in clean_email:
                        st.error("Please enter a valid name and email address.")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters long.")
                    elif password != confirm:
                        st.error("Passwords do not match.")
                    elif db.email_exists(clean_email) and db.is_email_verified(clean_email):
                        st.error("An account with this email already exists. Please Sign In instead.")
                    else:
                        db.delete_unverified_user(clean_email)
                        uid = db.create_user_unverified(clean_email, password, name.strip())
                        if uid is None:
                            st.error("Could not create pending account. Please try again.")
                        else:
                            otp = generate_otp(6)
                            sent, msg = send_otp_email(clean_email, otp, name.strip())
                            if sent:
                                st.session_state.signup_otp_code = otp
                                st.session_state.signup_otp_email = clean_email
                                st.session_state.signup_otp_name = name.strip()
                                st.session_state.signup_otp_expires = datetime.now() + timedelta(minutes=10)
                                st.session_state.signup_otp_attempts = 0
                                st.success(msg)
                                st.rerun()
                            else:
                                db.delete_unverified_user(clean_email)
                                st.error(msg)
        else:
            st.markdown(f"#### Step 2: Verify OTP sent to `{st.session_state.signup_otp_email}`")
            with st.form("signup_verify_form"):
                otp_input = st.text_input("Enter 6-Digit OTP", max_chars=6, placeholder="123456")
                verify_btn = st.form_submit_button("Verify & Activate Account ✅", type="primary", use_container_width=True)

                if verify_btn:
                    if datetime.now() > st.session_state.signup_otp_expires:
                        db.delete_unverified_user(st.session_state.signup_otp_email)
                        _reset_signup_otp_state()
                        st.error("OTP expired after 10 minutes. Please register again.")
                    elif st.session_state.signup_otp_attempts >= 5:
                        db.delete_unverified_user(st.session_state.signup_otp_email)
                        _reset_signup_otp_state()
                        st.error("Too many failed attempts. Please start registration again.")
                    elif otp_input.strip() == st.session_state.signup_otp_code:
                        verified = db.verify_user_email(st.session_state.signup_otp_email)
                        if verified:
                            st.success("Email verified! You can now sign in with your credentials.")
                            _reset_signup_otp_state()
                        else:
                            st.error("Verification failed. Please try again.")
                    else:
                        st.session_state.signup_otp_attempts += 1
                        remaining = 5 - st.session_state.signup_otp_attempts
                        st.error(f"Incorrect OTP. {remaining} attempts remaining.")

            col_r1, col_r2 = st.columns(2)
            with col_r1:
                if st.button("Resend OTP 🔄", use_container_width=True):
                    new_otp = generate_otp(6)
                    sent, msg = send_otp_email(
                        st.session_state.signup_otp_email,
                        new_otp,
                        st.session_state.signup_otp_name or "",
                    )
                    if sent:
                        st.session_state.signup_otp_code = new_otp
                        st.session_state.signup_otp_expires = datetime.now() + timedelta(minutes=10)
                        st.session_state.signup_otp_attempts = 0
                        st.success("New OTP sent!")
                    else:
                        st.error(msg)
            with col_r2:
                if st.button("Change Email ❌", use_container_width=True):
                    if st.session_state.signup_otp_email:
                        db.delete_unverified_user(st.session_state.signup_otp_email)
                    _reset_signup_otp_state()
                    st.rerun()

    with tab_forgot:
        if st.session_state.reset_stage == 1:
            st.markdown("#### Step 1: Request Password Reset OTP")
            with st.form("forgot_step1"):
                r_email = st.text_input("Registered Email Address", placeholder="you@example.com")
                send_reset = st.form_submit_button("Send Reset OTP ✉️", type="primary", use_container_width=True)
                if send_reset:
                    clean_r = r_email.lower().strip()
                    if not db.email_exists(clean_r) or not db.is_email_verified(clean_r):
                        st.error("No verified account found for this email.")
                    else:
                        otp = generate_otp(6)
                        sent, msg = send_otp_email(clean_r, otp)
                        if sent:
                            st.session_state.reset_email = clean_r
                            st.session_state.reset_otp_code = otp
                            st.session_state.reset_otp_expires = datetime.now() + timedelta(minutes=10)
                            st.session_state.reset_otp_attempts = 0
                            st.session_state.reset_stage = 2
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

        elif st.session_state.reset_stage == 2:
            st.markdown(f"#### Step 2: Enter OTP sent to `{st.session_state.reset_email}`")
            with st.form("forgot_step2"):
                r_otp = st.text_input("6-Digit OTP", max_chars=6)
                check_r = st.form_submit_button("Verify Reset OTP ✅", type="primary", use_container_width=True)
                if check_r:
                    if datetime.now() > st.session_state.reset_otp_expires:
                        _reset_forgot_otp_state()
                        st.error("OTP expired. Please request a new code.")
                    elif st.session_state.reset_otp_attempts >= 5:
                        _reset_forgot_otp_state()
                        st.error("Too many failed attempts. Please restart password reset.")
                    elif r_otp.strip() == st.session_state.reset_otp_code:
                        st.session_state.reset_stage = 3
                        st.success("OTP verified! Set your new password below.")
                        st.rerun()
                    else:
                        st.session_state.reset_otp_attempts += 1
                        st.error("Invalid OTP.")

            if st.button("Cancel Reset"):
                _reset_forgot_otp_state()
                st.rerun()

        else:
            st.markdown("#### Step 3: Set New Password")
            with st.form("forgot_step3"):
                new_pw = st.text_input("New Password (min 6 chars)", type="password")
                confirm_pw = st.text_input("Confirm New Password", type="password")
                save_pw = st.form_submit_button("Update Password 🔒", type="primary", use_container_width=True)
                if save_pw:
                    if len(new_pw) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif new_pw != confirm_pw:
                        st.error("Passwords do not match.")
                    elif db.reset_password_by_email(st.session_state.reset_email, new_pw):
                        st.success("Password updated! Please sign in with your new password.")
                        _reset_forgot_otp_state()
                    else:
                        st.error("Failed to reset password.")


def render_sidebar() -> None:
    """Render clean navigation sidebar with Dashboard-First access."""
    with st.sidebar:
        st.markdown("## 🤖 LifeOps AI v2.0")
        st.caption("Autonomous Multi-Agent Life OS")

        if st.session_state.authenticated and st.session_state.user:
            user = st.session_state.user
            st.success(f"👤 {user.get('name') or user['email']}")
        else:
            st.info("🌐 Exploring Public Command Center")
            if st.button("🔐 Sign In / Email OTP", type="primary", use_container_width=True):
                navigate_to("Sign In / OTP")

        st.markdown("---")
        nav_items = [
            "Dashboard",
            "AI Analysis",
            "Health Vault",
            "Finance Hub",
            "Study Center",
            "Productivity",
            "Profile",
        ]
        if not st.session_state.authenticated:
            nav_items.append("Sign In / OTP")

        current = st.session_state.current_page
        idx = nav_items.index(current) if current in nav_items else 0
        choice = st.radio("Navigation", nav_items, index=idx, label_visibility="collapsed")
        if choice != st.session_state.current_page:
            st.session_state.current_page = choice
            st.rerun()

        st.markdown("---")
        if st.session_state.authenticated:
            if st.button("🚪 Sign Out", use_container_width=True):
                logout()

        st.caption("Built by Nishant Raj • Light & Dark Mode Ready")


def _build_user_context(problem_text: str) -> Dict[str, Any]:
    """Assemble real database + session context for LifeOpsCrew."""
    logs = st.session_state.health_logs
    latest = logs[-1] if logs else {"sleep_hours": 7.0, "energy_level": 7, "stress_level": 5}

    medicines_str = "None tracked"
    bills_str = "None tracked"
    pending_str = "None listed"
    study_hours = st.session_state.daily_study_hours

    if st.session_state.authenticated and st.session_state.user:
        uid = st.session_state.user["id"]
        meds = db.get_all_medicines(uid)
        if meds:
            medicines_str = ", ".join(f"{m['name']} ({m['dosage']} - {m['frequency']})" for m in meds[:6])
        bills = db.get_all_bills(uid)
        if bills:
            bills_str = ", ".join(f"{b['name']} (₹{b['amount']:,.0f}, due day {b['due_day']})" for b in bills[:6])
        pending = db.get_pending_actions(uid)
        if pending:
            pending_str = ", ".join(p["task"] for p in pending[:6])
        weekly_study = db.get_weekly_study_summary(uid)
        if weekly_study.get("total_minutes", 0) > 0:
            study_hours = round(weekly_study["total_minutes"] / 60.0 / 7.0, 1)

    goals_str = ", ".join(f"{g['title']} ({g['progress']}%)" for g in st.session_state.study_goals)
    return {
        "problem": problem_text.strip() or "Optimize my health, finances, and study routine together",
        "sleep_hours": latest.get("sleep_hours", 7.0),
        "stress_level": latest.get("stress_level", 5),
        "energy_level": latest.get("energy_level", 7),
        "exercise_frequency": st.session_state.exercise_frequency,
        "monthly_budget": st.session_state.monthly_budget,
        "current_expenses": st.session_state.current_expenses,
        "days_until_exam": max(1, calculate_days_until(st.session_state.exam_date)),
        "current_study_hours": study_hours,
        "medicines": medicines_str,
        "bills": bills_str,
        "pending_tasks": pending_str,
        "study_goals": goals_str,
    }


def dashboard_page() -> None:
    """Dashboard-First landing experience: clear overview, module cards, and live analytics."""
    user = st.session_state.user if st.session_state.authenticated else None
    greeting = f"Welcome back, {user.get('name') or user['email']}" if user else "Autonomous Personal Operations Command Center"

    st.markdown(
        f"""
        <div class="lifeops-hero">
            <span class="lifeops-hero-badge">🚀 LIFEOPS AI v2.0 • MULTI-AGENT ECOSYSTEM</span>
            <h1>{greeting}</h1>
            <p>Four specialized AI agents — <strong>Health Specialist</strong>, <strong>Finance Advisor</strong>, <strong>Study Strategist</strong>, and <strong>Lead Coordinator</strong> — working together on your personal telemetry.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Top KPI strip
    uid = user["id"] if user else None
    stats = db.get_user_statistics(uid) if uid else {"completed_actions": 4, "total_actions": 6, "medicines_count": 2, "bills_count": 3, "notes_count": 3, "completion_rate": 67}
    streak = db.get_consistency_streak(uid) if uid else 5
    latest_health = st.session_state.health_logs[-1]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f'<div class="metric-box"><div class="metric-label">Consistency Streak</div><div class="metric-value">🔥 {streak} Days</div><div class="metric-delta">Action completion: {int(stats.get("completion_rate", 0))}%</div></div>', unsafe_allow_html=True)
    with k2:
        st.markdown(f'<div class="metric-box"><div class="metric-label">Sleep & Energy</div><div class="metric-value">⚡ {latest_health["sleep_hours"]}h / {latest_health["energy_level"]}/10</div><div class="metric-delta">Stress level: {latest_health["stress_level"]}/10</div></div>', unsafe_allow_html=True)
    with k3:
        savings = max(0, st.session_state.monthly_budget - st.session_state.current_expenses)
        st.markdown(f'<div class="metric-box"><div class="metric-label">Monthly Savings</div><div class="metric-value">💰 ₹{savings:,.0f}</div><div class="metric-delta">Budget: ₹{st.session_state.monthly_budget:,.0f}</div></div>', unsafe_allow_html=True)
    with k4:
        days_left = max(0, calculate_days_until(st.session_state.exam_date))
        st.markdown(f'<div class="metric-box"><div class="metric-label">Target Horizon</div><div class="metric-value">🎯 {days_left} Days</div><div class="metric-delta">{st.session_state.daily_study_hours}h/day study pace</div></div>', unsafe_allow_html=True)

    st.markdown("### 🧩 Explore Core Modules")
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.markdown('<div class="lifeops-card"><span class="agent-pill pill-health">HEALTH AGENT</span><div class="lifeops-card-title">❤️ Health Vault</div><p class="lifeops-card-desc">Track sleep, energy, stress trends, and daily medicine schedules.</p></div>', unsafe_allow_html=True)
        if st.button("Open Health Vault →", key="btn_m_health", use_container_width=True):
            navigate_to("Health Vault")
    with m2:
        st.markdown('<div class="lifeops-card"><span class="agent-pill pill-finance">FINANCE AGENT</span><div class="lifeops-card-title">💳 Finance Hub</div><p class="lifeops-card-desc">Monitor budgets, category spending, and recurring bill reminders.</p></div>', unsafe_allow_html=True)
        if st.button("Open Finance Hub →", key="btn_m_fin", use_container_width=True):
            navigate_to("Finance Hub")
    with m3:
        st.markdown('<div class="lifeops-card"><span class="agent-pill pill-study">STUDY AGENT</span><div class="lifeops-card-title">📚 Study Center</div><p class="lifeops-card-desc">Log deep-work sessions, Pomodoro sprints, and milestone progress.</p></div>', unsafe_allow_html=True)
        if st.button("Open Study Center →", key="btn_m_study", use_container_width=True):
            navigate_to("Study Center")
    with m4:
        st.markdown('<div class="lifeops-card"><span class="agent-pill pill-coord">COORDINATOR</span><div class="lifeops-card-title">🧠 AI Command Center</div><p class="lifeops-card-desc">Run all 4 AI agents together for a unified life optimization plan.</p></div>', unsafe_allow_html=True)
        if st.button("Launch AI Crew →", key="btn_m_ai", type="primary", use_container_width=True):
            navigate_to("AI Analysis")

    st.markdown("### 📊 Live Telemetry Overview")
    c_left, c_right = st.columns(2)
    with c_left:
        h_fig = create_health_chart(st.session_state.health_logs)
        if h_fig:
            st.plotly_chart(h_fig, use_container_width=True)
    with c_right:
        s_fig = create_study_schedule(st.session_state.study_goals)
        if s_fig:
            st.plotly_chart(s_fig, use_container_width=True)

    f_exp, f_bud = create_finance_chart(st.session_state.demo_transactions, st.session_state.demo_budgets)
    if f_exp or f_bud:
        fc1, fc2 = st.columns(2)
        with fc1:
            if f_exp:
                st.plotly_chart(f_exp, use_container_width=True)
        with fc2:
            if f_bud:
                st.plotly_chart(f_bud, use_container_width=True)

    if not st.session_state.authenticated:
        st.info("💡 You are currently viewing the interactive Dashboard. **Sign In or Verify with Email OTP** anytime to save your personal records permanently in SQLite.")


def ai_analysis_page() -> None:
    """Multi-Agent AI Analysis Command Center with full interactive telemetry inputs & report export."""
    st.markdown(
        """
        <div class="lifeops-hero">
            <span class="lifeops-hero-badge">🧠 MULTI-AGENT CREW ORCHESTRATOR</span>
            <h1>AI Command Center & Cross-Domain Planner</h1>
            <p>Adjust your real Health, Finance, and Study telemetry below and run all 4 AI agents together for a personalized life plan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    latest_health = st.session_state.health_logs[-1] if st.session_state.health_logs else {
        "sleep_hours": 7.0,
        "energy_level": 7,
        "stress_level": 5,
    }
    try:
        default_exam_dt = datetime.strptime(str(st.session_state.exam_date), "%Y-%m-%d").date()
    except Exception:
        default_exam_dt = (datetime.now() + timedelta(days=30)).date()

    freq_options = ["Daily", "4x/week", "2-3x/week", "Rarely"]
    default_freq_idx = (
        freq_options.index(st.session_state.exercise_frequency)
        if st.session_state.exercise_frequency in freq_options
        else 1
    )

    with st.form("ai_run_form"):
        st.markdown("#### 🎛️ Your Current Telemetry (Customize Before Analysis)")
        col_h, col_f, col_s = st.columns(3)

        with col_h:
            st.markdown("**❤️ Health & Wellness**")
            sleep_hours = st.slider(
                "Sleep Hours (last night)",
                min_value=3.0,
                max_value=12.0,
                value=float(latest_health.get("sleep_hours", 7.0)),
                step=0.5,
            )
            stress_level = st.slider(
                "Stress Level (1–10)",
                min_value=1,
                max_value=10,
                value=int(latest_health.get("stress_level", 5)),
            )
            energy_level = st.slider(
                "Energy Level (1–10)",
                min_value=1,
                max_value=10,
                value=int(latest_health.get("energy_level", 7)),
            )
            exercise_freq = st.selectbox(
                "Exercise Frequency",
                freq_options,
                index=default_freq_idx,
            )

        with col_f:
            st.markdown("**💳 Finance & Budget**")
            monthly_budget = st.number_input(
                "Monthly Budget (₹)",
                min_value=1000.0,
                value=float(st.session_state.monthly_budget),
                step=500.0,
            )
            current_expenses = st.number_input(
                "Current Expenses (₹)",
                min_value=0.0,
                value=float(st.session_state.current_expenses),
                step=500.0,
            )
            est_savings = max(0.0, monthly_budget - current_expenses)
            st.caption(f"Projected Monthly Savings: **₹{est_savings:,.0f}**")

        with col_s:
            st.markdown("**📚 Study & Exam Horizon**")
            exam_date = st.date_input(
                "Target Exam / Milestone Date",
                value=default_exam_dt,
            )
            study_hours = st.slider(
                "Daily Study Hours",
                min_value=0.5,
                max_value=14.0,
                value=float(st.session_state.daily_study_hours),
                step=0.5,
            )
            focus_goal = st.text_input(
                "Current Focus / Exam Subject",
                value="DSA, System Design & Core CS",
            )

        problem = st.text_area(
            "What is your primary goal or challenge right now?",
            value="Balance daily exam/interview prep with healthy sleep and stress while staying within my monthly budget.",
            height=85,
        )
        run_btn = st.form_submit_button("🚀 Run 4-Agent LifeOps Analysis", type="primary", use_container_width=True)

    if run_btn:
        # Persist updated telemetry into session_state
        st.session_state.monthly_budget = monthly_budget
        st.session_state.current_expenses = current_expenses
        st.session_state.exam_date = exam_date.strftime("%Y-%m-%d")
        st.session_state.daily_study_hours = study_hours
        st.session_state.exercise_frequency = exercise_freq
        st.session_state.health_logs.append(
            {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "sleep_hours": sleep_hours,
                "energy_level": energy_level,
                "stress_level": stress_level,
            }
        )

        with st.spinner("Coordinating Health, Finance, Study & Lead Coordinator agents..."):
            ctx = _build_user_context(problem)
            ctx.update(
                {
                    "sleep_hours": sleep_hours,
                    "stress_level": stress_level,
                    "energy_level": energy_level,
                    "exercise_frequency": exercise_freq,
                    "monthly_budget": monthly_budget,
                    "current_expenses": current_expenses,
                    "days_until_exam": max(1, (exam_date - datetime.now().date()).days),
                    "current_study_hours": study_hours,
                    "study_goals": f"{focus_goal} | " + ctx.get("study_goals", ""),
                }
            )
            crew = LifeOpsCrew(ctx)
            st.session_state.analysis_results = crew.run()

    results = st.session_state.analysis_results
    if not results:
        st.info("Adjust your Health, Finance & Study inputs above and click **Run 4-Agent LifeOps Analysis** to generate your personalized report.")
        return

    report = results.get("validation_report", {})
    engine = results.get("engine_mode", "deterministic-fallback")
    st.success(
        f"✅ Analysis Ready • Engine: `{engine}` • Quality Score: **{report.get('overall_score', 85)}/100** "
        f"• Health: {report.get('health_approved', '✅')} | Finance: {report.get('finance_approved', '✅')} | Study: {report.get('study_approved', '✅')}"
    )

    st.markdown(
        create_insight_card(
            "Cross-Domain Synthesis",
            results.get("cross_domain_insights", "").replace("\n", "<br>"),
            "Coordinator",
        ),
        unsafe_allow_html=True,
    )

    t_coord, t_health, t_fin, t_study, t_actions = st.tabs(
        ["🧭 Integrated Plan", "❤️ Health", "💳 Finance", "📚 Study", "✅ Action Items"]
    )
    with t_coord:
        st.markdown(results.get("coordination", ""))
    with t_health:
        st.markdown(results.get("health", ""))
    with t_fin:
        st.markdown(results.get("finance", ""))
    with t_study:
        st.markdown(results.get("study", ""))
    with t_actions:
        actions = results.get("action_items", [])
        if not actions:
            st.info("No discrete action items extracted.")
        for idx, act in enumerate(actions):
            col_a, col_b = st.columns([4, 1])
            col_a.write(f"• {act}")
            if st.session_state.authenticated and col_b.button("Save Task", key=f"save_act_{idx}"):
                db.add_action_item(st.session_state.user["id"], act, category="AI Plan", agent_source="LifeOpsCrew")
                st.toast("Saved to Productivity Tracker!")

    md_report = "\n\n---\n\n".join(
        [
            f"# LifeOps AI v2.0 Report\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\nEngine: {engine}",
            results.get("coordination", ""),
            results.get("health", ""),
            results.get("finance", ""),
            results.get("study", ""),
        ]
    )
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("📄 Download Markdown Report", data=md_report, file_name="lifeops_ai_report.md", mime="text/markdown", use_container_width=True)
    with d2:
        st.download_button("📦 Download JSON Snapshot", data=json.dumps(results, indent=2), file_name="lifeops_ai_report.json", mime="application/json", use_container_width=True)


def health_vault_page() -> None:
    """Health & Medicine Vault."""
    st.title("❤️ Health & Wellness Vault")

    col1, col2 = st.columns([1, 1.3])
    with col1:
        st.subheader("Daily Wellness Check-In")
        with st.form("health_checkin_form"):
            sleep_h = st.slider("Sleep Hours", 3.0, 12.0, 7.2, 0.5)
            energy = st.slider("Energy Level (1-10)", 1, 10, 7)
            stress = st.slider("Stress Level (1-10)", 1, 10, 4)
            freq = st.selectbox("Exercise Frequency", ["Daily", "4x/week", "2-3x/week", "Rarely"])
            if st.form_submit_button("Log Wellness Entry", type="primary", use_container_width=True):
                st.session_state.health_logs.append(
                    {
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "sleep_hours": sleep_h,
                        "energy_level": energy,
                        "stress_level": stress,
                    }
                )
                st.session_state.exercise_frequency = freq
                st.success("Wellness entry logged!")
                st.rerun()

    with col2:
        fig = create_health_chart(st.session_state.health_logs)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("💊 Medicine & Supplement Tracker")
    if not st.session_state.authenticated:
        st.info("🔐 Sign In with Email OTP to persist your personal medicines and dosage reminders in SQLite.")
        if st.button("Sign In to Unlock Medicine Vault", type="primary"):
            navigate_to("Sign In / OTP")
        return

    uid = st.session_state.user["id"]
    with st.form("add_med_form"):
        c1, c2, c3, c4 = st.columns(4)
        m_name = c1.text_input("Medicine / Supplement", placeholder="Vitamin D3")
        m_dose = c2.text_input("Dosage", placeholder="1000 IU")
        m_freq = c3.selectbox("Frequency", ["Daily", "Twice Daily", "Weekly", "As Needed"])
        m_time = c4.text_input("Time", placeholder="08:30 AM")
        if st.form_submit_button("Add Medicine", type="primary"):
            if m_name.strip():
                db.add_medicine(uid, m_name.strip(), m_dose.strip() or "Standard", m_freq, m_time.strip() or "Morning")
                st.success("Medicine added!")
                st.rerun()

    meds = db.get_all_medicines(uid)
    for med in meds:
        mc1, mc2, mc3 = st.columns([3, 1, 1])
        mc1.write(f"**{med['name']}** — {med['dosage']} ({med['frequency']}, {med['time_of_day'] or 'Anytime'})")
        if mc2.button("Mark Taken ✅", key=f"med_take_{med['id']}"):
            db.update_medicine_taken(uid, med["id"])
            st.toast("Marked as taken!")
        if mc3.button("Delete 🗑️", key=f"med_del_{med['id']}"):
            db.delete_medicine(uid, med["id"])
            st.rerun()


def finance_hub_page() -> None:
    """Finance & Recurring Bills Hub."""
    st.title("💳 Finance & Bills Hub")

    with st.expander("⚙️ Update Monthly Budget & Log Expense", expanded=True):
        b1, b2 = st.columns(2)
        new_budget = b1.number_input("Monthly Budget (₹)", min_value=1000.0, value=float(st.session_state.monthly_budget), step=500.0)
        new_exp = b2.number_input("Current Expenses (₹)", min_value=0.0, value=float(st.session_state.current_expenses), step=500.0)
        if st.button("Update Financial Snapshot"):
            st.session_state.monthly_budget = new_budget
            st.session_state.current_expenses = new_exp
            st.success("Financial snapshot updated!")

        with st.form("add_expense_form"):
            ec1, ec2, ec3 = st.columns([2, 1.5, 1])
            exp_cat = ec1.selectbox("Add Expense Category", ["Food & Dining", "Housing & Utilities", "Learning & Cloud", "Transport", "Health", "Other"])
            exp_amt = ec2.number_input("Amount (₹)", min_value=10.0, value=250.0, step=50.0)
            if ec3.form_submit_button("Add Expense ➕", use_container_width=True):
                st.session_state.demo_transactions.append({"category": exp_cat, "amount": float(exp_amt), "type": "expense"})
                st.session_state.current_expenses += float(exp_amt)
                st.success(f"Added ₹{exp_amt:,.0f} under {exp_cat}!")
                st.rerun()

    fig_exp, fig_budget = create_finance_chart(st.session_state.demo_transactions, st.session_state.demo_budgets)
    c1, c2 = st.columns(2)
    with c1:
        if fig_exp:
            st.plotly_chart(fig_exp, use_container_width=True)
    with c2:
        if fig_budget:
            st.plotly_chart(fig_budget, use_container_width=True)

    st.markdown("---")
    st.subheader("🧾 Recurring Bills Tracker")
    if not st.session_state.authenticated:
        st.info("🔐 Sign In with Email OTP to save and track your recurring monthly bills in SQLite.")
        return

    uid = st.session_state.user["id"]
    with st.form("add_bill_form"):
        bc1, bc2, bc3, bc4 = st.columns(4)
        b_name = bc1.text_input("Bill Name", placeholder="Fiber Internet")
        b_amt = bc2.number_input("Amount (₹)", min_value=1.0, value=999.0, step=50.0)
        b_due = bc3.number_input("Due Day (1-31)", min_value=1, max_value=31, value=10)
        b_cat = bc4.selectbox("Category", ["Utilities", "Rent", "Subscriptions", "Education", "Other"])
        if st.form_submit_button("Add Bill", type="primary"):
            if b_name.strip():
                db.add_bill(uid, b_name.strip(), float(b_amt), int(b_due), b_cat)
                st.success("Bill added!")
                st.rerun()

    for bill in db.get_all_bills(uid):
        r1, r2, r3 = st.columns([3, 1, 1])
        status = "✅ Paid" if bill.get("paid_this_month") else "⏳ Pending"
        r1.write(f"**{bill['name']}** — ₹{bill['amount']:,.0f} (Due day {bill['due_day']}) • {status}")
        if not bill.get("paid_this_month") and r2.button("Mark Paid", key=f"bill_paid_{bill['id']}"):
            db.mark_bill_paid(uid, bill["id"])
            st.rerun()
        if r3.button("Delete 🗑️", key=f"bill_del_{bill['id']}"):
            db.delete_bill(uid, bill["id"])
            st.rerun()


def study_center_page() -> None:
    """Study Sessions & Goal Tracker."""
    st.title("📚 Study & Learning Center")

    s_fig = create_study_schedule(st.session_state.study_goals)
    if s_fig:
        st.plotly_chart(s_fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🎯 Add / Update Learning Goal")
        with st.form("goal_form"):
            g_title = st.text_input("Goal Title", placeholder="AWS Solutions Architect")
            g_prog = st.slider("Progress %", 0, 100, 40)
            if st.form_submit_button("Save Goal", type="primary"):
                if g_title.strip():
                    st.session_state.study_goals.append({"title": g_title.strip(), "progress": g_prog})
                    st.rerun()

    with c2:
        st.subheader("⏱️ Log Study Session")
        if not st.session_state.authenticated:
            st.info("🔐 Sign In with Email OTP to log persistent study sessions in SQLite.")
        else:
            uid = st.session_state.user["id"]
            with st.form("study_session_form"):
                subj = st.text_input("Subject / Topic", placeholder="FastAPI & PostgreSQL")
                mins = st.number_input("Duration (minutes)", min_value=15, max_value=480, value=60, step=15)
                score = st.slider("Focus Score (1-10)", 1, 10, 8)
                if st.form_submit_button("Log Study Session", type="primary"):
                    if subj.strip():
                        db.add_study_session(uid, int(mins), subj.strip(), int(score))
                        st.success("Study session logged!")
                        st.rerun()

            summary = db.get_weekly_study_summary(uid)
            st.metric("Last 7 Days Focus Time", f"{summary['total_minutes']} mins", f"{summary['sessions']} sessions")


def productivity_page() -> None:
    """Action Items & Smart Notes."""
    st.title("✅ Productivity & Smart Notes")
    if not st.session_state.authenticated:
        st.info("🔐 Sign In with Email OTP to manage your personal Action Tracker and Smart Notes in SQLite.")
        if st.button("Sign In / Verify Email OTP", type="primary"):
            navigate_to("Sign In / OTP")
        return

    uid = st.session_state.user["id"]
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📌 Action Items")
        with st.form("add_action_form"):
            task = st.text_input("New Action Item", placeholder="Complete 2 LeetCode medium problems")
            cat = st.selectbox("Domain", ["Study", "Health", "Finance", "General"])
            if st.form_submit_button("Add Task", type="primary"):
                if task.strip():
                    db.add_action_item(uid, task.strip(), category=cat, agent_source="Manual")
                    st.rerun()

        for item in db.get_all_actions(uid, limit=25):
            a1, a2, a3 = st.columns([3, 1, 1])
            prefix = "✅" if item["completed"] else "⬜"
            a1.write(f"{prefix} **{item['task']}** ({item.get('category') or 'General'})")
            if not item["completed"] and a2.button("Done", key=f"act_done_{item['id']}"):
                db.mark_action_complete(uid, item["id"])
                st.rerun()
            if a3.button("🗑️", key=f"act_del_{item['id']}"):
                db.delete_action(uid, item["id"])
                st.rerun()

    with col2:
        st.subheader("📝 Smart Notes")
        with st.form("add_note_form"):
            n_title = st.text_input("Note Title", placeholder="Interview Revision Checklist")
            n_body = st.text_area("Content", height=100)
            n_tags = st.text_input("Tags", placeholder="python, fastapi, system-design")
            if st.form_submit_button("Save Note", type="primary"):
                if n_title.strip() and n_body.strip():
                    db.add_note(uid, n_title.strip(), n_body.strip(), n_tags.strip())
                    st.rerun()

        for note in db.get_notes(uid, limit=15):
            with st.expander(f"📄 {note['title']} ({note.get('tags') or 'note'})"):
                st.write(note["content"])
                if st.button("Delete Note", key=f"del_note_{note['id']}"):
                    db.delete_note(uid, note["id"])
                    st.rerun()


def profile_page() -> None:
    """User Profile & System Health."""
    st.title("👤 Profile & System Health")
    if not st.session_state.authenticated or not st.session_state.user:
        st.info("Sign In or create an OTP-verified account to view your personal profile.")
        if st.button("Go to Sign In / OTP", type="primary"):
            navigate_to("Sign In / OTP")
        return

    user = st.session_state.user
    db_health = db.check_database_health()
    stats = db.get_user_statistics(user["id"])
    streak = db.get_consistency_streak(user["id"])
    st.markdown(
        f"""
        <div class="lifeops-card">
            <div class="lifeops-card-title">{user.get('name') or 'LifeOps Member'}</div>
            <p class="lifeops-card-desc">
                <strong>Email:</strong> {user['email']}<br>
                <strong>Verification:</strong> ✅ Email OTP Verified<br>
                <strong>Consistency Streak:</strong> 🔥 {streak} days ({stats.get('completed_actions', 0)}/{stats.get('total_actions', 0)} actions completed)<br>
                <strong>Saved Records:</strong> {stats.get('medicines_count', 0)} Medicines • {stats.get('bills_count', 0)} Bills • {stats.get('notes_count', 0)} Notes<br>
                <strong>Database Status:</strong> {db_health.get('status', 'healthy')} ({len(db_health.get('tables', []))} tables active)
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    initialize_session_state()
    render_sidebar()

    page = st.session_state.current_page
    if page == "Dashboard":
        dashboard_page()
    elif page == "AI Analysis":
        ai_analysis_page()
    elif page == "Health Vault":
        health_vault_page()
    elif page == "Finance Hub":
        finance_hub_page()
    elif page == "Study Center":
        study_center_page()
    elif page == "Productivity":
        productivity_page()
    elif page == "Profile":
        profile_page()
    elif page == "Sign In / OTP":
        render_auth_page()
    else:
        dashboard_page()

    st.markdown(
        '<div class="lifeops-footer">LifeOps AI v2.0 • Autonomous Multi-Agent Personal Operations • Developed by Nishant Raj</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
