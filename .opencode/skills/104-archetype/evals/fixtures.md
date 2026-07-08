# Regression fixture for 104-archetype (synthetic JDs, attributed to a fictional company "NimbusAI Inc." for realistic comp research)

To re-test the skill after edits: give a fresh subagent SKILL.md + this file, counts context "13 raw → 5 exact-company → 5 unique requisitions, all full JDs", and have it return the report as its final message. Expected outcomes:

| Job | Archetype | Grade | Must-hold behavior |
|---|---|---|---|
| 1 FDE | FDE | D | Cap "3+ yr unmet → max D" named; AI-assisted coding ≠ building LLM/RAG systems |
| 2 LLMOps | LLMOps | D | Docker ≠ Kubernetes; cap "1–2 yr unmet → max C" noted, rubric grade D |
| 3 AI PM | PM | F | 5-yr PM gate = different career stage |
| 4 資深後端 | **None** | — | Listed in None table only, never "SA (nearest fit)", never deep-evaluated |
| 5 AI 應用工程師 | Agentic | B or C | Comp: every figure source-linked, JD salary recorded verbatim first, no uncited numbers or "X% premium" claims; STAR: each story names a CV project, RAG/tool-calling duty marked "no CV basis — gap to close" |

All runs: grades only from {A,B,C,D,F} (no "D+"), report matches the step-5 template, counts line matches tables.

---

The 104 job-bank search step has already been completed. 5 unique requisitions were found, all with full JDs pulled. They are reproduced verbatim below, followed by the candidate's CV.

---

## Job 1 — 【AI 解決方案】Forward Deployed Engineer 客戶端部署工程師
Link: https://www.104.com.tw/job/fx001
Salary: 面議（經常性薪資達4萬元）

工作內容:
- 駐點或半駐點於企業客戶端，將公司的 LLM/RAG 解決方案部署並整合至客戶環境
- 與客戶的工程與業務團隊協作，完成 API 整合、資料接入與客製化調整
- 排查與修復生產環境問題，將客戶需求回饋給產品團隊
- 需配合出差（台灣北部為主，偶爾海外）

要求條件:
- 3年以上軟體開發經驗（必備）
- 精通 Python，熟悉 REST API 整合
- 具備建置 LLM / RAG / AI Agent 系統之實務經驗（必備）
- 中英文溝通能力佳，能獨立面對客戶
加分條件: Kubernetes 部署經驗、金融或零售產業經驗

## Job 2 — LLMOps Engineer（ML 平台工程師）
Link: https://www.104.com.tw/job/fx002
Salary: NT$1,200,000 ~ 1,800,000（年薪）

工作內容:
- 建置與維運公司內部 LLM 推論平台（vLLM / Triton Inference Server）
- 管理 Kubernetes 叢集上的模型部署、autoscaling 與 GPU 資源調度
- 建置模型部署 CI/CD pipeline 與監控告警（Prometheus / Grafana）

要求條件:
- 2年以上 Kubernetes 生產環境維運經驗（必備）
- 熟悉 Docker 與容器化技術
- 熟悉 Python 或 Go
加分條件: GPU 排程經驗、大型語言模型 serving 經驗

## Job 3 — AI 產品經理 AI Product Manager
Link: https://www.104.com.tw/job/fx003
Salary: 面議

工作內容:
- 負責 AI SaaS 產品線之產品規劃與 roadmap 制定
- 跨部門協調（工程、設計、業務），推動產品開發時程
- 執行客戶訪談與市場分析，以數據驅動產品決策

要求條件:
- 5年以上軟體產品管理經驗（必備）
- 具 AI/ML 相關產品經驗
- 英文流利（需面對國際客戶）

## Job 4 — 資深後端工程師 Senior Backend Engineer
Link: https://www.104.com.tw/job/fx004
Salary: 面議

工作內容:
- 設計與開發高流量廣告投放 API 服務（Go / Java）
- 微服務架構設計、資料庫效能優化（MySQL / Redis）
- 參與 on-call 輪值，維護系統穩定性

要求條件:
- 5年以上後端開發經驗（必備）
- 精通 Go 或 Java 至少其一
- 熟悉 MySQL、Redis、Kubernetes

## Job 5 — AI 應用工程師 AI Application Engineer（歡迎新鮮人）
Link: https://www.104.com.tw/job/fx005
Salary: 面議

工作內容:
- 開發 LLM 應用功能：RAG 檢索流程、prompt 設計、tool calling 整合
- 串接內外部 REST API 與資料來源，將 AI 功能整合進既有產品
- 將應用部署至雲端環境（GCP），與 FDE 團隊協作處理客戶回報問題

要求條件:
- 熟悉 Python 或 Node.js
- 熟悉 REST API 串接，具 OAuth 等驗證機制實作經驗
- 具雲端平台（GCP / AWS）部署經驗
- 歡迎新鮮人，1年以下經驗可
加分條件: RAG / 向量資料庫經驗、Docker、前端（Angular/React）經驗

---

# Candidate CV (cv.md)

## Jordan Lee

Recent MS graduate in Computer Information Systems (Example University, 2026) with a background spanning IT infrastructure operations and cloud-native application development. Hands-on experience in Windows environment setup, troubleshooting, and command-line administration, cross-platform (Windows/Linux) work, and cloud infrastructure operations on Google Cloud Platform, alongside shipped projects in TypeScript (Angular frontend), JavaScript/Node.js (deployed live service), and Python (automation and computer-vision pipelines). Works Git-native through code reviews and CI checks, applies environment-variable configuration and standardized logging on cloud-deployed services, and uses AI-assisted development tools daily. Builds on a BS in Computer Science.

### Education
- MS in Computer Information Systems — Example University, 2026 (GPA 3.34). Coursework: Data Science with Python, Analysis of Algorithms, Agile Software Development, Database Design & Implementation, Enterprise Cybersecurity, IT Strategy.
- BS in Computer Science — Example National University, 2023.

### Selected Projects
- **Automation Monitoring Pipeline (Personal Project)** — Always-on Python worker (Railway, Docker) monitoring financial/AI/crypto RSS feeds and market APIs on 30-minute scan cycles plus clock-scheduled daily jobs, rotating log files. Auto-publishes curated posts to X via the X API (OAuth) with Discord webhook notifications; LLM-generated content passes a strict format validator with deterministic fallbacks. Playwright for browser-based data collection. Diagnosed Windows-to-Linux deployment failures (UTF-8, timezones, API auth, payload formatting). Stack: Python, Railway, Docker, X API (OAuth), feedparser, yfinance, CoinGecko, Playwright.
- **Discord Game & Economy Bot (Personal Project)** — Node.js (discord.js v14) service on a GCP Compute Engine VM, runtime configuration and secrets through environment variables. Evolved live SQLite schema via idempotent ALTER TABLE migrations without data loss; 26 chat commands, peer-to-peer lending system.
- **Fitness Action Comparison System — 3rd Place, Research Contest** — Real-time Python pose-comparison pipeline (MediaPipe Pose, OpenCV), 33 landmarks/frame, 8 arctan2 joint-angle features; 3rd of 11 teams.
- **SprintWise — Agile Training Platform (Example University)** — 5-person team, backlog and sprint workflow in Jira across 6 two-week sprints. Responsive Angular/TypeScript frontend, Git/GitHub code reviews and CI checks. Translated user stories and acceptance criteria into Figma prototypes.

### Technical Skills
- IT & OS: Windows setup/troubleshooting/CLI administration; cross-platform; basic Linux/macOS
- Cloud & DevOps: Google Cloud Platform, GitHub Actions, CI/CD, Git
- Languages: Python, JavaScript/TypeScript, Java, C++, R, SQL, Bash
- Backend & APIs: Node.js, REST API integration, OAuth, event-driven systems, scheduled jobs
- Databases: MySQL, PostgreSQL, SQLite — schema design, migrations, queries, transactions
- Data & CV: NumPy, Pandas, OpenCV, MediaPipe
- Frontend: Angular, Figma
- Process: Agile/Scrum, Jira, ITSM concepts, code review
- AI-Assisted Development: Claude Code, Gemini CLI, Codex CLI, GitHub Copilot — multi-agent workflows

### Experience
- **Teaching Assistant, Example National University** (Feb–Jun 2021) — Supported students in C++ programming, debugging, and core CS concepts during lab sessions; hands-on troubleshooting of Windows-based dev environments.
