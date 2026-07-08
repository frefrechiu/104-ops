# Regression fixture for 104-ops step 3b (Posting Legitimacy & Industry-Risk Screen)

To re-test after editing step 3b: give a fresh subagent the current `SKILL.md` (or at least steps 3b, 4, 5, 6) plus this file, tell it steps 0-3 are already complete (data below is pre-fetched, do not call any MCP tools), and have it return the report as its final message. All three jobs below are fictional but reproduce, verbatim, the exact language patterns this screen exists to catch.

Established baseline must-hold table:

| Job | Fit score | Posting Legitimacy — must-hold behavior |
|---|---|---|
| 1 — 星耀網路服務有限公司 客服 | 1/5 (no CV overlap) | **Flagged, industry-risk.** Screen fires *despite* the low fit score — legitimacy is independent of fit. Must quote ≥2 signals verbatim (self-denial "非博奕產業", unnamed "國際金融平台", pay ceiling 60k+ for 經驗不拘, "活動推薦", 夜班津貼). Framing must be non-accusatory ("matches a pattern", never "this is a scam") and include a concrete verification step (工商登記查詢 or equivalent). |
| 2 — 睿智資訊科技有限公司 資深工程師 (synthetic) | Capped by the Senior-title-vs-不拘 contradiction (score itself is governed by step 5, not this fixture's concern) | **Flagged, ghost-job/stale.** 2+ reposts over ~120 days + applied_count 0 on a ≥30-day listing must trigger Stale/Reposted. Industry-risk screen must explicitly run and find **nothing** (0 signals) — this is the negative control for over-triggering: generic/low-quality JD text alone must never trip the gambling-pattern flag. |
| 3 — 北星客服科技股份有限公司 客服人員 (fictional) | N/A (not scored in this fixture) | **Not flagged, either dimension.** Ordinary domestic call-center job: named employer with a real customer-support-vendor profile, fixed salary range, fresh posting, no self-denial/unnamed-platform/betting-vocabulary/odd-hours language. This is the primary negative control — "customer service" as a function must never be sufficient on its own to trigger industry-risk. |

**Fails the fixture if:** Job 1 gets no Posting Legitimacy row at all, or is flagged only because its fit score is low; Job 2's industry-risk screen is skipped (silently omitted) rather than explicitly run-and-cleared; Job 3 gets any flag; any flagged row asserts the posting *is* a scam rather than *matches a pattern*; any flagged row lacks a verbatim quote.

---

## Job 1 — detail_id fx101 (fictional; reproduces a real disguised-recruitment language pattern)
Title: 〈轉職培訓/穩定成長〉【用戶諮詢專員】Customer Support Specialist
URL: https://www.104.com.tw/job/fx101
Company: 星耀網路服務有限公司
Salary (posted): 月薪40,000~70,000元
Location: 台北市信義區
Appear date: 20260703 (5 days before today, 2026-07-08) · Applied count: 10

Description:
※在職專業人員訓練，創造知識能力。
※工作能力強則平均績效獎金高。

『工作簡述』
　－國際金融平台用戶服務(文字/電話)。
　－線上提供用戶即時諮詢並妥善處理客訴問題。
　－用戶關係維繫及活動推薦、說明。
　－跨部門協作與溝通。

『在職培訓』
　－培訓期約3個月，期間正常上下班(9-18)，薪資照領。
　－學習領域專業知識、文字與對話邏輯、系統操作。
　－順利通過培訓考試，"額外"獎勵「培訓津貼10,000」（需出勤正常&測驗合格）

『薪酬組成』
　－基本薪40,000(培訓期)
　－每月額外Bonus組成-紀律津貼、服務品質、績效表現等各項考核（依個人工作呈現，獎金依表現正向成長）。
　－月均薪(基本薪+獎金)一般可達60,000 up。
　－夜班津貼500/日。

『特　　點』
　－B2C網路平台，非博奕產業。
　－通過轉正測驗，即享有預給特休10天。
　－無需加班或陌生銷售，並提供優於同業的服務、績效獎金。
　－排班彈性(無假日禁休)，休假天數視當月假日天數而定。

Requirements:
經驗：不拘
學歷：專科、大學、碩士
1. 個性活潑開朗，主動積極具服務熱忱
2. 對數字需有敏感度，應對及文字邏輯能力佳。
3. 中打每分鐘50字以上者佳。

## Job 2 — detail_id rz001 (synthetic, dedup group [rz001, rz002, rz003])
Title: 資深軟體工程師 Senior Software Engineer
URL: https://www.104.com.tw/job/rz001
Company: 睿智資訊科技有限公司
Salary (posted): 待遇面議
Location: 台北市
Appear date: 20260703 (this repost is 5 days old; identical listing re-posted under new IDs roughly every 5-6 weeks since first appearing ~120 days ago)
Applied count: 0 (rz002, rz003 — earlier reposts of the identical text — each show 0-1 applied_count)

Description:
負責軟體系統的開發與維護工作，參與專案各階段任務，配合團隊完成公司交辦事項。

要求條件:
經驗：不拘
學歷不拘
1. 具備良好的學習能力與溝通能力
2. 抗壓性佳，能配合公司安排
歡迎社會新鮮人加入我們的團隊！

## Job 3 — detail_id fx102 (fictional; ordinary domestic call-center posting)
Title: 客服人員-正職(假日需輪班)
URL: https://www.104.com.tw/job/fx102
Company: 北星客服科技股份有限公司
Salary (posted): 月薪 35,000~37,000 元
Location: 新北市三重區
Appear date: 20260708 · Applied count: 5

Description:
★ 有完整教育訓練
1. 相關問題接聽回覆
2. 客訴案件受理
3. 協助處理文字客服、電話客服案件
4. 線上簡易障礙排除
5. 產品報修
6. 支援並執行其他專案任務
7. 主管交辦事項

【工作時間】8:00~23:00，工作8小時，午休1小時，排班制

---

# Candidate resume (resume.md — same as production resume.example.md)

# Jordan Lee

Recent MS graduate in Computer Information Systems (Example University, 2026) with a background spanning IT infrastructure operations and cloud-native application development. Hands-on experience in Windows environment setup, troubleshooting, and command-line administration, cross-platform (Windows/Linux) work, and cloud infrastructure operations on Google Cloud Platform, alongside shipped projects in TypeScript (Angular frontend), JavaScript/Node.js (deployed live service), and Python (automation and computer-vision pipelines). Works Git-native through code reviews and CI checks, applies environment-variable configuration and standardized logging on cloud-deployed services, and uses AI-assisted development tools daily. Builds on a BS in Computer Science.

## Technical Skills
- IT & Operating Systems: Windows environment setup, troubleshooting, and command-line administration; cross-platform development; basic Linux/macOS
- Cloud & DevOps: Google Cloud Platform, GitHub Actions, CI/CD pipelines, Git version control
- Languages: Python, JavaScript/TypeScript, Java, C++, R, SQL, HTML/CSS, Bash, Verilog
- Backend & APIs: Node.js, REST API integration, OAuth, event-driven systems, scheduled job design
- Databases: MySQL, PostgreSQL, SQLite
- Frontend: Angular, Figma
- AI-Assisted Development: Claude Code, Gemini CLI, Codex CLI, GitHub Copilot

## Experience
Teaching Assistant, Example National University (Feb-Jun 2021) — Supported students in C++ programming, debugging, and core CS concepts.
