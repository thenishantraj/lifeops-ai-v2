<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=28&pause=1000&color=6366F1&center=true&vCenter=true&width=760&lines=LifeOps+AI+v2.0+%E2%80%94+Autonomous+Personal+Operations;Multi-Agent+Health,+Finance+%26+Study+Intelligence;Real+Email+OTP+Auth+%2B+Adaptive+Command+Center" alt="LifeOps AI v2.0 Typing Banner" />

# 🤖 LifeOps AI v2.0

**An Autonomous Multi-Agent Personal Operations Ecosystem unifying Health, Finance, Study Strategy, and Cross-Domain Life Coordination into one adaptive Command Center.**

[![Live App](https://img.shields.io/badge/Live%20App-LifeOps%20AI%20v2.0-10B981?style=for-the-badge&logo=streamlit&logoColor=white)](https://lifeops-ai-v2.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Adaptive%20UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini AI](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![SQLite](https://img.shields.io/badge/SQLite-Persistent%20Vault-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

</div>

---

## 🌟 Vision & Highlights

Personal productivity tools are usually fragmented—one app for health logs, another for budgets, another for study sprints, and none of them talk to each other. **LifeOps AI v2.0** solves this by combining **four collaborating AI specialist agents** with a **Dashboard-First Command Center**, **Email OTP Security**, and **theme-adaptive Light & Dark analytics**.

- **Dashboard-First Experience:** Visitors immediately explore live interactive KPIs, wellness/finance/study charts, and the AI Command Center without hitting a login wall.
- **Real Email OTP Authentication:** Secure Gmail SMTP SSL verification for new account activation and a 3-step OTP Forgot-Password recovery flow.
- **Resilient Multi-Model AI Engine:** Powered by Gemini `2.5 Flash` with automatic `1.5 Flash` fallback and deterministic telemetry-grounded synthesis so analysis never fails.
- **Adaptive Light & Dark Mode:** Clean glassmorphic cards and transparent Plotly visualizations engineered to stay crisp in both Light and Dark themes.

---

## 🧩 Core Modules & Multi-Agent Architecture

| Module / Agent | Role in Ecosystem | Key Capabilities |
| :--- | :--- | :--- |
| ❤️ **Health Specialist & Vault** | Biometric & Habit Intelligence | Sleep, energy, and stress trend analytics + persistent medicine & dosage tracking |
| 💳 **Finance Advisor & Hub** | Cashflow & Risk Management | 50/30/20 allocation diagnostics, category expense breakdown, and recurring bill tracking |
| 📚 **Study Strategist & Center** | Deep Work & Milestone Planning | Pomodoro sprint blocks, active recall tactics, weekly focus hours, and goal progress bars |
| 🧠 **Lead LifeOps Coordinator** | Cross-Domain Synthesis | Resolves conflicts across sleep, budget, and study load into one daily operating plan + Markdown/JSON export |
| ✅ **Productivity & Smart Notes** | Execution Layer | Action-item streak tracking and tagged revision notes persisted per verified user |

---

## 🔄 Functional Workflow

```mermaid
flowchart LR
    U[Visitor / Verified User] --> D[Dashboard-First Command Center]
    D --> Auth[Email OTP Sign-Up / Reset]
    Auth --> DB[(SQLite Personal Vault)]
    D --> Modules[Health • Finance • Study • Notes]
    Modules --> DB
    DB --> Crew[Multi-Agent LifeOps Crew]
    Crew --> H[Health Agent]
    Crew --> F[Finance Agent]
    Crew --> S[Study Agent]
    H & F & S --> C[Lead Coordinator & Cross-Domain Insights]
    C --> Export[Interactive Plan + MD / JSON Report]
```

---

## 🛠️ Technology Stack

- **Frontend & Visualization:** Streamlit, Custom Adaptive CSS (Light & Dark), Plotly Express & Graph Objects
- **AI Orchestration:** LangChain Google GenAI (`gemini-2.5-flash` / `gemini-1.5-flash` + deterministic fallback)
- **Authentication & Security:** SHA-256 Password Hashing, 6-Digit Email OTP (Gmail SMTP SSL), `st.secrets` & Environment Isolation
- **Persistence:** Multi-table SQLite Vault (`users`, `action_items`, `medicines`, `bills`, `study_sessions`, `smart_notes`)

---

<div align="center">

### 👨‍💻 Developed By **Nishant Raj**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Nishant%20Raj-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/thenishantraj)
[![GitHub](https://img.shields.io/badge/GitHub-thenishantraj-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/thenishantraj)
[![Email](https://img.shields.io/badge/Email-nishantraj6581%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:nishantraj6581@gmail.com)

</div>
