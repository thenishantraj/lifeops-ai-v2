import os
import json
import random
import re
import smtplib
import ssl
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv


def get_professional_styles() -> str:
    """Return adaptive Light/Dark-mode-safe CSS styles for LifeOps AI v2.0."""
    return """
    <style>
    /* Keep Streamlit header visible for sidebar toggle & Light/Dark theme switcher */
    header[data-testid="stHeader"] {
        background: transparent;
    }

    /* Smooth container spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1220px;
    }

    /* Hero Banner */
    .lifeops-hero {
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.16) 0%, rgba(16, 185, 129, 0.14) 55%, rgba(14, 165, 233, 0.14) 100%);
        border: 1px solid rgba(99, 102, 241, 0.28);
        border-radius: 18px;
        padding: 28px 32px;
        margin-bottom: 24px;
        backdrop-filter: blur(10px);
    }

    .lifeops-hero-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.4px;
        background: rgba(99, 102, 241, 0.18);
        border: 1px solid rgba(99, 102, 241, 0.35);
        color: #818cf8;
        margin-bottom: 10px;
    }

    .lifeops-hero h1 {
        margin: 0 0 8px 0;
        font-size: 2rem;
        font-weight: 800;
        line-height: 1.2;
    }

    .lifeops-hero p {
        margin: 0;
        font-size: 1rem;
        opacity: 0.88;
        line-height: 1.55;
    }

    /* Adaptive Glassmorphic Cards */
    .lifeops-card {
        background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        border: 1px solid rgba(128, 128, 128, 0.22);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .lifeops-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.55);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    }

    .lifeops-card-title {
        font-size: 1.08rem;
        font-weight: 700;
        margin: 0 0 6px 0;
    }

    .lifeops-card-desc {
        font-size: 0.9rem;
        opacity: 0.82;
        line-height: 1.5;
        margin: 0;
    }

    /* Domain Accent Cards */
    .agent-pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .pill-health { background: rgba(16, 185, 129, 0.16); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.35); }
    .pill-finance { background: rgba(245, 158, 11, 0.16); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.35); }
    .pill-study { background: rgba(59, 130, 246, 0.16); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.35); }
    .pill-coord { background: rgba(139, 92, 246, 0.16); color: #8b5cf6; border: 1px solid rgba(139, 92, 246, 0.35); }

    /* Stat Metric Box */
    .metric-box {
        background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        border: 1px solid rgba(128, 128, 128, 0.22);
        border-radius: 12px;
        padding: 16px 18px;
        text-align: left;
    }
    .metric-label {
        font-size: 0.82rem;
        opacity: 0.75;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 1.65rem;
        font-weight: 800;
        margin: 4px 0 2px 0;
    }
    .metric-delta {
        font-size: 0.8rem;
        opacity: 0.85;
    }

    /* Professional Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    /* Auth Card */
    .auth-panel {
        background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin-top: 8px;
    }

    /* Subtle Footer */
    .lifeops-footer {
        margin-top: 36px;
        padding-top: 16px;
        border-top: 1px solid rgba(128, 128, 128, 0.22);
        text-align: center;
        font-size: 0.85rem;
        opacity: 0.78;
    }
    </style>
    """


def load_env() -> Optional[str]:
    """Load environment variables from .env and return Google API key if available."""
    load_dotenv()
    return get_google_api_key()


def get_google_api_key() -> Optional[str]:
    """Read GOOGLE_API_KEY safely from Streamlit secrets first, then environment variables."""
    try:
        if hasattr(st, "secrets") and "GOOGLE_API_KEY" in st.secrets:
            val = str(st.secrets["GOOGLE_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass

    val = os.getenv("GOOGLE_API_KEY", "").strip()
    return val if val else None


def _get_smtp_credentials() -> Tuple[Optional[str], Optional[str]]:
    """Read Gmail SMTP credentials safely from Streamlit secrets or environment variables."""
    sender: Optional[str] = None
    password: Optional[str] = None

    try:
        if hasattr(st, "secrets"):
            sender = st.secrets.get("SENDER_EMAIL") or st.secrets.get("EMAIL_USER")
            password = st.secrets.get("APP_PASSWORD") or st.secrets.get("EMAIL_PASSWORD")
    except Exception:
        pass

    sender = sender or os.getenv("SENDER_EMAIL") or os.getenv("EMAIL_USER")
    password = password or os.getenv("APP_PASSWORD") or os.getenv("EMAIL_PASSWORD")

    if sender:
        sender = str(sender).strip()
    if password:
        password = str(password).replace(" ", "").strip()

    return (sender or None), (password or None)


def _get_secret_or_env(key: str) -> Optional[str]:
    """Read a secret from st.secrets first, then environment variables."""
    try:
        if hasattr(st, "secrets") and key in st.secrets:
            val = str(st.secrets[key]).strip()
            if val:
                return val
    except Exception:
        pass
    val = os.getenv(key, "").strip()
    return val if val else None


def generate_otp(length: int = 6) -> str:
    """Generate a numeric one-time password."""
    return "".join(str(random.randint(0, 9)) for _ in range(length))


def send_otp_email(recipient_email: str, otp_code: str, user_name: str = "") -> Tuple[bool, str]:
    """
    Send a 6-digit verification OTP to the user's email.
    Priority:
      1. OTP_WEBHOOK_URL (Google Apps Script / HTTPS webhook over port 443 — never blocked on Streamlit Cloud)
      2. BREVO_API_KEY (Brevo transactional HTTPS API over port 443)
      3. Gmail SMTP (port 587 STARTTLS -> port 465 SSL)
    """
    display_name = user_name.strip() if user_name and user_name.strip() else "there"

    subject = "Your LifeOps AI v2.0 Verification Code"
    html_body = f"""
    <html>
      <body style="font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f6fb; padding: 24px;">
        <div style="max-width: 520px; margin: 0 auto; background: #ffffff; border-radius: 12px; padding: 28px; box-shadow: 0 4px 16px rgba(0,0,0,0.08);">
          <h2 style="margin-top: 0; color: #4f46e5;">LifeOps AI v2.0 Verification</h2>
          <p style="color: #334155; font-size: 15px;">Hi {display_name},</p>
          <p style="color: #334155; font-size: 15px;">Use the verification code below to confirm your LifeOps AI account. This code expires in <strong>10 minutes</strong>.</p>
          <div style="text-align: center; margin: 24px 0;">
            <span style="display: inline-block; font-size: 30px; font-weight: 700; letter-spacing: 8px; padding: 14px 28px; background: #eef2ff; color: #4338ca; border-radius: 10px; border: 1px solid #c7d2fe;">
              {otp_code}
            </span>
          </div>
          <p style="color: #64748b; font-size: 13px;">If you did not request this code, you can safely ignore this email.</p>
          <hr style="border: none; border-top: 1px solid #e2e8f0; margin: 20px 0;">
          <p style="color: #94a3b8; font-size: 12px; margin: 0;">LifeOps AI v2.0 • Autonomous Personal Operations</p>
        </div>
      </body>
    </html>
    """
    text_body = (
        f"Hi {display_name},\n\n"
        f"Your LifeOps AI v2.0 verification code is: {otp_code}\n\n"
        "This code will expire in 10 minutes.\n"
        "If you did not request this code, please ignore this email.\n"
    )

    # 1. HTTPS Webhook / Google Apps Script (bypasses Streamlit Cloud SMTP port blocks)
    webhook_url = _get_secret_or_env("OTP_WEBHOOK_URL")
    if webhook_url:
        payload_dict = {
            "to": recipient_email,
            "subject": subject,
            "html": html_body,
            "text": text_body,
            "otp": otp_code,
            "name": display_name,
        }
        try:
            import requests as _requests

            resp = _requests.post(
                webhook_url,
                json=payload_dict,
                headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"},
                timeout=20,
                allow_redirects=True,
            )
            if 200 <= resp.status_code < 300:
                return True, f"Verification code sent to {recipient_email}."
            if resp.status_code in (401, 403):
                return (
                    False,
                    "OTP Webhook returned 403 Forbidden. In Google Apps Script: Deploy -> Manage deployments -> Edit -> set 'Who has access' to 'Anyone' and redeploy.",
                )
            return False, f"OTP Webhook HTTP {resp.status_code}: {resp.text[:180]}"
        except ImportError:
            pass
        except Exception as exc:
            return False, f"OTP Webhook error: {exc}"

        try:
            payload = json.dumps(payload_dict).encode("utf-8")
            req = urllib.request.Request(
                webhook_url,
                data=payload,
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                if 200 <= resp.status < 300:
                    return True, f"Verification code sent to {recipient_email}."
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                return (
                    False,
                    "OTP Webhook returned 403 Forbidden. In Google Apps Script: Deploy -> Manage deployments -> Edit -> set 'Who has access' to 'Anyone' and redeploy.",
                )
            return False, f"OTP Webhook error: HTTP Error {exc.code}: {exc.reason}"
        except Exception as exc:
            return False, f"OTP Webhook error: {exc}"

    # 2. Brevo HTTPS API (optional alternative over port 443)
    brevo_key = _get_secret_or_env("BREVO_API_KEY")
    sender_email, app_password = _get_smtp_credentials()
    if brevo_key and sender_email:
        try:
            payload = json.dumps(
                {
                    "sender": {"name": "LifeOps AI", "email": sender_email},
                    "to": [{"email": recipient_email, "name": display_name}],
                    "subject": subject,
                    "htmlContent": html_body,
                    "textContent": text_body,
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                "https://api.brevo.com/v3/smtp/email",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "api-key": brevo_key,
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                if 200 <= resp.status < 300:
                    return True, f"Verification code sent to {recipient_email}."
        except Exception as exc:
            return False, f"Brevo API error: {exc}"

    # 3. Direct Gmail SMTP (works locally or on hosts allowing outbound ports 587/465)
    if not sender_email or not app_password:
        return (
            False,
            "Email OTP service is not configured. Set OTP_WEBHOOK_URL (recommended for Streamlit Cloud) or SENDER_EMAIL + APP_PASSWORD in Secrets.",
        )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"LifeOps AI <{sender_email}>"
    msg["To"] = recipient_email
    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    context = ssl.create_default_context()
    last_error: Optional[Exception] = None

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(sender_email, app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return True, f"Verification code sent to {recipient_email}."
    except smtplib.SMTPAuthenticationError:
        return (
            False,
            "SMTP authentication failed. Verify SENDER_EMAIL and 16-char Gmail App Password in Streamlit Secrets.",
        )
    except Exception as exc:
        last_error = exc

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=20) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return True, f"Verification code sent to {recipient_email}."
    except smtplib.SMTPAuthenticationError:
        return (
            False,
            "SMTP authentication failed. Verify SENDER_EMAIL and 16-char Gmail App Password in Streamlit Secrets.",
        )
    except Exception as exc:
        return (
            False,
            f"SMTP ports 587/465 were closed by host ({exc}; 587: {last_error}). On Streamlit Cloud, add OTP_WEBHOOK_URL in Secrets to send via HTTPS.",
        )


def format_date(date_str: str) -> str:
    """Format date string nicely."""
    try:
        dt = datetime.fromisoformat(str(date_str).replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y")
    except Exception:
        return str(date_str)


def calculate_days_until(target_date: str) -> int:
    """Calculate days until target date."""
    try:
        target = datetime.strptime(str(target_date), "%Y-%m-%d").date()
        today = datetime.now().date()
        return (target - today).days
    except Exception:
        return 0


def create_health_chart(health_logs: List[Dict[str, Any]]) -> Optional[go.Figure]:
    """Create a theme-adaptive Plotly health trends chart."""
    if not health_logs:
        return None

    df = pd.DataFrame(health_logs)
    if "date" not in df.columns:
        return None

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date")
    if df.empty:
        return None

    fig = go.Figure()

    if "sleep_hours" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["sleep_hours"],
                name="Sleep (hrs)",
                line=dict(color="#10b981", width=3),
                mode="lines+markers",
            )
        )

    if "energy_level" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["energy_level"],
                name="Energy (1-10)",
                line=dict(color="#f59e0b", width=3),
                mode="lines+markers",
            )
        )

    if "stress_level" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["stress_level"],
                name="Stress (1-10)",
                line=dict(color="#ef4444", width=3, dash="dot"),
                mode="lines+markers",
            )
        )

    fig.update_layout(
        title="Health & Wellness Trends",
        xaxis_title="Date",
        yaxis_title="Score / Hours",
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=360,
        margin=dict(l=24, r=24, t=48, b=24),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(128,128,128,0.18)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.18)")
    return fig


def create_finance_chart(
    transactions: List[Dict[str, Any]],
    budgets: List[Dict[str, Any]],
) -> Tuple[Optional[go.Figure], Optional[go.Figure]]:
    """Create theme-adaptive Plotly finance charts."""
    fig_exp = None
    fig_budget = None

    if transactions:
        df = pd.DataFrame(transactions)
        if "type" in df.columns and "category" in df.columns and "amount" in df.columns:
            expenses = df[df["type"] == "expense"]
            if not expenses.empty:
                by_cat = expenses.groupby("category", as_index=False)["amount"].sum()
                fig_exp = px.pie(
                    by_cat,
                    values="amount",
                    names="category",
                    title="Expense Breakdown by Category",
                    hole=0.42,
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                fig_exp.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=350,
                    margin=dict(l=20, r=20, t=48, b=20),
                )

    if budgets:
        df_b = pd.DataFrame(budgets)
        if {"category", "monthly_limit", "current_spent"}.issubset(df_b.columns):
            fig_budget = go.Figure(
                data=[
                    go.Bar(name="Spent", x=df_b["category"], y=df_b["current_spent"], marker_color="#ef4444"),
                    go.Bar(name="Limit", x=df_b["category"], y=df_b["monthly_limit"], marker_color="#3b82f6"),
                ]
            )
            fig_budget.update_layout(
                barmode="group",
                title="Monthly Budget vs Actual Spend",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                margin=dict(l=24, r=24, t=48, b=24),
            )
            fig_budget.update_xaxes(showgrid=False)
            fig_budget.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.18)")

    return fig_exp, fig_budget


def create_study_schedule(goals: List[Dict[str, Any]]) -> Optional[go.Figure]:
    """Create theme-adaptive Plotly study goal progress chart."""
    if not goals:
        return None

    df = pd.DataFrame(goals)
    if "title" not in df.columns or "progress" not in df.columns:
        return None

    df = df.sort_values("progress", ascending=True)
    fig = px.bar(
        df,
        x="progress",
        y="title",
        orientation="h",
        title="Learning Goal Progress (%)",
        text="progress",
        color="progress",
        color_continuous_scale="Viridis",
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(
        xaxis=dict(range=[0, 112], showgrid=True, gridcolor="rgba(128,128,128,0.18)"),
        yaxis_title="",
        xaxis_title="Completion %",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=24, r=24, t=48, b=24),
        coloraxis_showscale=False,
    )
    return fig


def create_insight_card(title: str, content: str, agent: str, color: str = "#3b82f6") -> str:
    """Create a theme-adaptive formatted insight card."""
    agent_colors = {
        "Health": "#10b981",
        "Finance": "#f59e0b",
        "Study": "#3b82f6",
        "Coordinator": "#8b5cf6",
        "Reflection": "#6366f1",
    }
    card_color = agent_colors.get(agent, color)

    return f"""
    <div style="
        background: linear-gradient(135deg, {card_color}1f, {card_color}0a);
        border-left: 4px solid {card_color};
        border-top: 1px solid rgba(128,128,128,0.18);
        border-right: 1px solid rgba(128,128,128,0.18);
        border-bottom: 1px solid rgba(128,128,128,0.18);
        padding: 20px 22px;
        border-radius: 12px;
        margin: 14px 0;
    ">
        <div style="display: flex; align-items: center; margin-bottom: 10px;">
            <span style="
                width: 10px;
                height: 10px;
                background-color: {card_color};
                border-radius: 50%;
                display: inline-block;
                margin-right: 10px;
            "></span>
            <h4 style="margin: 0; color: {card_color}; font-weight: 700; font-size: 16px;">{title}</h4>
        </div>
        <p style="margin: 0; color: inherit; line-height: 1.6; font-size: 14px; opacity: 0.92;">{content}</p>
        <div style="
            margin-top: 14px;
            padding-top: 10px;
            border-top: 1px solid rgba(128,128,128,0.2);
            font-size: 12px;
            opacity: 0.72;
        ">
            🤖 <strong>Agent:</strong> {agent} | 🚀 <strong>LifeOps AI v2.0</strong>
        </div>
    </div>
    """


def parse_agent_output(output: str) -> Dict[str, Any]:
    """Parse agent output into structured data."""
    try:
        if "```json" in output:
            json_str = output.split("```json")[1].split("```")[0].strip()
        elif "```" in output:
            json_str = output.split("```")[1].strip()
            if json_str.startswith("json"):
                json_str = json_str[4:].strip()
        else:
            start_idx = output.find("{")
            end_idx = output.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = output[start_idx : end_idx + 1]
            else:
                return {"raw_output": output}
        return json.loads(json_str)
    except Exception:
        return {"raw_output": output}


def extract_action_items(text: str) -> List[str]:
    """Extract potential action items from text."""
    patterns = [
        r"•\s*(.*?\.)",
        r"\d+\.\s*(.*?\.)",
        r"-\s*(.*?\.)",
        r"Action:\s*(.*?\.)",
        r"Task:\s*(.*?\.)",
        r"Do:\s*(.*?\.)",
    ]
    actions: List[str] = []
    for pattern in patterns:
        actions.extend(re.findall(pattern, text))

    cleaned: List[str] = []
    seen = set()
    for action in actions:
        item = action.strip()
        if len(item) > 12 and not item.startswith("http") and item.lower() not in seen:
            seen.add(item.lower())
            cleaned.append(item[:200])
    return cleaned[:10]


def create_weekly_summary(data: Dict[str, Any]) -> str:
    """Create a weekly summary from user metrics."""
    return f"""
## Weekly Summary - {datetime.now().strftime('%B %d, %Y')}

**Performance Metrics:**
- Actions Completed: {data.get('completed', 0)}/{data.get('total', 0)}
- Study Hours: {data.get('study_hours', 0)}
- Exercise Sessions: {data.get('exercise', 0)}
- Average Sleep: {data.get('sleep_avg', 0):.1f} hours

**Financial Summary:**
- Budget Spent: ₹{data.get('spent', 0):,.2f}
- Savings: ₹{data.get('savings', 0):,.2f}
- Bills Paid: {data.get('bills_paid', 0)}

**Health Indicators:**
- Average Stress: {data.get('stress_avg', 0)}/10
- Energy Level: {data.get('energy_avg', 0)}/10
- Focus Score: {data.get('focus_avg', 0)}/10
"""
