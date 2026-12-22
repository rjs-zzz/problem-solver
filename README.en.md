# Problem-Solver

[한국어 README](README.md)

> **The skills themselves are Korean-only** — instructions, prompts and output are in Korean. This page is an English overview.

A structured problem-solving Claude Skill that walks any work problem
through **6 phases** (Framing → Structuring → Root Cause → Options →
Decision → Reporting), and runs every conclusion through a **five-axis
critical review** before it's finalized.

Triggers when you ask for a **single, defensible conclusion** (a choice, a
go/no-go, a root-cause finding) **as a decision report** — "review A vs. B and
write it up", "root-cause report", "go/no-go memo for the board". It stays out
of casual questions such as "which one is better?".

Especially useful for public-sector and government-agency work —
policy judgment calls, project reviews, and comparative decision
memos. The default output leads with the conclusion in a bulleted
structure, and every claim is tagged by evidence tier with facts kept
separate from assumptions — the kind of paper trail an audit or an
oversight board expects to see.

For building an actual plan document — a long-term development plan,
management plan, or business plan — use the companion
**[planning-suite](https://github.com/rjs-zzz/planning-suite)**
skill set instead ([English overview](https://github.com/rjs-zzz/planning-suite/blob/main/README.en.md)). It carries a matter from environmental scan
through goals, strategic initiatives, feasibility review, roadmap,
and feedback framework, producing output in a consistent report
format at every stage while automatically validating consistency
between phases.

## Quick start

1. **Install** — see [Install](#install). On Claude.ai you upload one zip (two if you also want red-team).
2. **Ask** in plain language (the skill and its output are Korean-only). If it does not trigger, prefix the request with "problem-solver로".
3. **What to prepare** — only two things are required: the problem statement, and the content of the options when you ask for a comparison. Success criteria, constraints, evidence (figures, quotes, regulations) and an `[조직 프로필]` (organization profile) block are recommended. Short runs stop only when a required input is missing, standard runs ask once if recommended inputs are missing, and formal runs wait for plan approval; after that nothing is asked and gaps are filled with labelled assumptions. The first page of the report lists the input status and the three inputs that would change the conclusion.
4. **Size** — say "약식으로" (1–3 pages, runs without asking), "표준으로" (5–10 pages) or "정식으로" (up to 15 pages, plan approval first).

**What the report contains** — formal reports include a legal/procedure check, comparable cases, a total-cost comparison (setup, operation, transition, exit), stakeholder impact, anticipated Q&A (board, supervising-body or external items), and a draft resolution for board items; standard reports include them only where they matter. Root-cause requests use a cause table (evidence, rival hypotheses, what is left to verify) instead of an option matrix. Unknown figures stay `[확인 필요]` (to be confirmed).

**Frontier scan** — for formal-scale runs, or when you ask for it, the skill runs one bounded web search before the analysis for recent theory, research, cases and policy changes relevant to the matter (short and standard runs skip it and note one line), using generalized queries only (no internal names or amounts). Only sources actually opened are cited, each judged adopt / reference / reject in an appendix. Say "탐색 생략" to skip or "탐색 강화" to widen it.

Mask personal and confidential data before uploading. One model performs both the analysis and the review, so have a person re-check important decisions.

## Why this skill

In a normal chat, Claude answers as soon as you ask. This skill
forces it to actually walk through consulting-grade methodology
instead.

- Enforces proven frameworks at each stage — **5 Whys, MECE logic
  trees, Kepner-Tregoe root-cause analysis, Working Backwards,
  weighted decision matrices**
- At standard/full scale, every conclusion passes through a
  **five-axis critical review** (A essence, B premises, C checklist
  audit, D upside, E full objection) — one pass based on a
  one-page brief and the draft itself, then a document-based defense verdict (holds / fails / unresolved
  (conditional)) and a final ruling (short-form scale: abbreviated
  C-axis checklist + one steelman pass). No persona role-play or debate rounds —
  one model playing several roles is not independent review; use
  red-team with a different model for that
- Options are scored in one matrix, then cross-checked from finance,
  field and audit viewpoints; only cells that would shift are flagged
  as contested (no averaging of role-played score sheets). Short runs use
  a simple ◎/△/× comparison instead
- Evidence is graded on a 4-tier scale (Tier 1: internal material you
  supply, down to Tier 4: press releases and blogs), with confirmed facts and
  assumptions always labeled separately
- Completion criteria, length caps, and report scale are defined up
  front so the process doesn't run indefinitely

## Independent review (red-team)

The plugin includes a second skill, **red-team**. A review done in the same conversation by the same model shares the author's reasoning and errors. For important decisions, run the critical review (module 06) **in a new conversation, outside any project, with a different model**. In Claude Code this runs automatically once the red-team path is chosen (see [Install](#install)); by hand:

1. In the original conversation (standard or formal scale), choose **red-team** when asked for the review path. The skill stops after the draft and emits an `[RT-PACKET]`.
2. Open a new conversation outside the project, pick a different model, and paste the whole response (or, where files are saved, the whole file it names) with "red-team으로".
3. The red-team skill checks the usage rules itself (same conversation? same model as `author_model`?) and will not offer "rules met" when they are violated. It returns an `[RT-RETURN]` block with an independence grade.
4. Paste `[RT-RETURN]` back into the original conversation. The author may supplement or accept findings but cannot overturn the ruling.

Rules and block schemas: [`shared/rt_protocol.md`](shared/rt_protocol.md). The skill text is Korean-only.

## Install

> **One page for Claude · ChatGPT · Gemini** (Korean): [INSTALL.md](INSTALL.md)

### Claude Code — one-line install (recommended)

```
/plugin marketplace add rjs-zzz/problem-solver
/plugin install problem-solver@problem-solver
```

What changes in Claude Code: the red-team step runs **automatically** in a `red-team-reviewer` sub-agent with a
separate context and a different model, and its `[RT-RETURN]` is applied without copy-paste.
Any finished document can be red-teamed with `/problem-solver:red-team-run <file>` (optional `--model sonnet`).
Formal-scale runs gather evidence in parallel: `evidence-researcher` sub-agents (Sonnet, read/search tools only) each take one
track (law, cases, figures; then one per option) and return `[EV-OUT]`; the main session judges and writes. Sub-agents never spawn
sub-agents. A cross-check by another vendor's model is optional, off by default, and paste-based unless you approve the package.
Reports are saved to `outputs/YYYYMMDD_<topic>_<type>_v1.md` in the working folder.

Third-party marketplaces do not auto-update by default: open `/plugin` → **Marketplaces**, select `problem-solver`, and choose **Update marketplace** or **Enable auto-update**.

### Claude.ai (web/desktop/mobile) — upload the zips

Download [`dist/problem-solver.zip`](dist/problem-solver.zip) and [`dist/red-team.zip`](dist/red-team.zip) and upload each as-is on the Skills upload screen (do not unzip or re-zip). For a new version, download the zip again and re-upload. The menu path varies by plan and date — see the [official guide](https://support.claude.com/en/articles/12512180). If you installed from the marketplace instead, check for updates on the marketplace management screen.

### ChatGPT · Gemini — same zip files

ChatGPT and Gemini read the same SKILL.md format (the Agent Skills standard). Use the `dist/` zips above as they are.

| AI | How |
|---|---|
| ChatGPT | Skills → Create → Upload from your computer, then upload the zip |
| Gemini (web gemini.google.com · Mac app) | Customize → Skills → Upload. If the zip is refused, unzip it and upload the skill folder |
| Gemini CLI | `gemini skills install https://github.com/rjs-zzz/problem-solver.git --path plugins/problem-solver/skills/problem-solver` (for red-team, end the path with `red-team`) |

- To invoke: `@skill-name` in ChatGPT, `/skill-name` in Gemini. Both may also pick the skill on their own when the request matches.
- In the ChatGPT desktop app you can also add `rjs-zzz/problem-solver` under Plugins → Add → Add a marketplace
  (OpenAI documents compatibility with Claude-format marketplaces). Availability on web and mobile varies by plan.
- When moving a document to another company's AI, generalize organization and personal names and leave out confidential originals.
- Menu names and support change with each vendor's updates (as of 2026-11).
- Running red-team in a different company's AI from the one that wrote the draft satisfies R3 (different model).

### See the output before installing

[`examples/00_입력점검-예시.md`](examples/00_입력점검-예시.md)
shows what a standard run asks before starting and how it is recorded on the first page.

[`examples/01_short-report_교육시스템-교체.md`](examples/01_short-report_교육시스템-교체.md)
shows a complete short-form run: conclusion and request, reframing and
quick diagnosis, a simple ◎/△/× comparison, a short critical review, next steps, and the assumption ledger.

## Structure

```
problem-solver/
├── .claude-plugin/
│   └── marketplace.json                # Marketplace catalog
├── .github/workflows/
│   └── validate.yml                    # Checks on every push and PR
├── plugins/problem-solver/
│   ├── .claude-plugin/plugin.json
│   ├── skills/
│   │   ├── problem-solver/
│   │   │   ├── SKILL.md                # Workflow control, triggers, scale table
│   │   │   ├── modules/
│   │   │   │   ├── 00_problem-framing.md   # Problem framing (5 Whys, Drucker reframing)
│   │   │   │   ├── 01_issue-structuring.md # MECE logic tree
│   │   │   │   ├── 02_root-cause.md        # Root cause (Kepner-Tregoe, rival hypotheses)
│   │   │   │   ├── 03_options.md           # Options (Working Backwards, comparable cases)
│   │   │   │   ├── 04_decision.md          # Scoring, sensitivity, total cost, reversibility
│   │   │   │   ├── 05_reporting.md         # Report writing (by conclusion type)
│   │   │   │   └── 06_critic-review.md     # Five-axis critical review (source)
│   │   │   ├── templates/
│   │   │   │   ├── report_short.md     # Short report (1–3 pages)
│   │   │   │   ├── report_full.md      # Standard / formal report (5–15 pages)
│   │   │   │   ├── decision_matrix.md  # Scoring, sensitivity, cross-check package
│   │   │   │   ├── intake_sheet.md     # Input sheet
│   │   │   │   └── data_block.md       # [DATA-PS-OUTPUT] hand-off schema
│   │   │   └── references/
│   │   │       ├── parallel_dispatch.md # Parallel evidence tracks (F1, F2)
│   │   │       ├── frontier_scan.md    # copy of shared/
│   │   │       └── rt_protocol.md      # copy of shared/
│   │   └── red-team/
│   │       ├── SKILL.md                # Usage rules → brief → five-axis review → [RT-RETURN]
│   │       ├── modules/06_critic-review.md # copy of problem-solver 06 (do not edit)
│   │       └── references/             # copies of frontier_scan.md, rt_protocol.md
│   ├── agents/                         # Claude Code only
│   │   ├── red-team-reviewer.md        # Independent red-team sub-agent
│   │   └── evidence-researcher.md      # Evidence sub-agent (also used by planning-suite)
│   ├── commands/
│   │   └── red-team-run.md             # Claude Code only — /problem-solver:red-team-run
│   └── evals/                          # Automated test cases (generated from evals/cases.md)
├── dist/                               # Zips for web upload (built by tools/build_dist.py)
│   ├── problem-solver.zip
│   └── red-team.zip
├── shared/                             # Shared references (copied into each skill)
│   ├── frontier_scan.md                # Frontier-scan procedure
│   └── rt_protocol.md                  # Red-team rules and block schemas
├── COMMON_CONTROLS.md                  # Source of the shared control block
├── evals/                              # Test cases (cases.md) and results/
├── examples/                           # Input check and short-report samples
├── tools/                              # sync_common.py · build_dist.py · build_evals.py · validate.py
├── INSTALL.md                          # Install guide for Claude, ChatGPT, Gemini (Korean)
├── README.md
├── README.en.md
├── CHANGELOG.md                        # Changelog
├── MAINTENANCE.md                      # Monthly improvement procedure
├── improvement_inbox.md                # Improvement inbox and verified trends
├── CLAUDE.md                           # Repository working rules
└── LICENSE
```

## Works Well With — Planning Suite

This skill is built for one thing: a **single conclusion** (a
choice, a go/no-go, a root-cause finding). If what you're actually
working on is a full plan document, or you want one of the
deliverables below, the separate
**[planning-suite](https://github.com/rjs-zzz/planning-suite)**
repository (P1–P6 + the control skill `planning-orchestrator`, 7
skills total) is the better fit.

| What you want | Which skill |
|---|---|
| A single conclusion (A vs. B, root-cause finding, go/no-go) | **this repository (problem-solver)** |
| Independent review of a finished document (new conversation, different model) | **this repository (red-team)** |
| Environmental scan (PEST, 3C, VRIO, SWOT) | planning-suite's `env-scanning-loop-p1` |
| Goal framework (mission, vision, OKR, KPI) | planning-suite's `goal-setting-loop-p2` |
| Strategic-initiative discovery (ERRC, portfolio) | planning-suite's `strategy-option-loop-p3` |
| Feasibility review (budget, legal, resource screening) | planning-suite's `feasibility-review-loop-p4` |
| Execution roadmap (RACI, milestones, KPI rollout) | planning-suite's `roadmap-design-loop-p5` |
| Feedback/monitoring framework | planning-suite's `feedback-loop-p6` |
| A full plan document, or 2+ phases needed in sequence | planning-suite's `planning-orchestrator` |

The two sets are designed to reference each other — if a
planning-suite skill hits a point where it needs a single judgment
call ("which of these options should we pick"), it delegates to this
skill; conversely, if this skill determines a request is really "a
component of a planning document," it points to the matching Phase
skill. Install both and this handoff happens automatically.
The decision comes back as a `[DATA-PS-OUTPUT]` block
(`templates/data_block.md`), so planning-suite inherits assumptions,
Go/No-Go conditions, and the execution outline without re-entry.

## Notes on use

- **Customizing for your organization**: the easiest way is to paste an
  `[조직 프로필]` (organization profile) block into the conversation. To set
  it for everyone, edit "상시 적용 맥락" in SKILL.md and "조직 맥락 체크포인트"
  at the end of modules 00–05 with your laws, stakeholders and evaluation framework.
- **Language**: the skills are Korean-only and write in Korean government
  report format. There is no English edition; to use them in English you
  would need to translate SKILL.md, the modules and the templates yourself.

## License

MIT License — free to use, modify, distribute, and use commercially.
Attribution isn't required, but it's appreciated.
