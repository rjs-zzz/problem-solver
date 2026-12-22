# Problem-Solver

[한국어 README](https://github.com/rjs-zzz/problem-solver)

A structured problem-solving Claude Skill that walks any work problem
through **6 phases** (Framing → Structuring → Root Cause → Options →
Decision → Reporting), and runs every conclusion through a **five-axis
critical review** before it's finalized.

Triggers on requests that need a **single, defensible conclusion**
(a choice, a go/no-go, a root-cause finding) — "should we do A or B",
"what's actually causing this", "help me decide".

Especially useful for public-sector and government-agency work —
policy judgment calls, project reviews, and comparative decision
memos. The default output leads with the conclusion in a bulleted
structure, and every claim is tagged by evidence tier with facts kept
separate from assumptions — the kind of paper trail an audit or an
oversight board expects to see.

For building an actual plan document — a long-term development plan,
management plan, or business plan — use the companion
**[planning-suite-en](https://github.com/rjs-zzz/planning-suite-en)**
skill set instead. It carries a matter from environmental scan
through goals, strategic initiatives, feasibility review, roadmap,
and feedback framework, producing output in a consistent report
format at every stage while automatically validating consistency
between phases.

## Quick start

1. **Install** — see [Install](#install). On Claude.ai you upload a single zip.
2. **Ask** in plain language (the skill and its output are Korean-only). If it does not trigger, prefix the request with "problem-solver로".
3. **What to prepare** — only two things are required: the problem statement, and the content of the options when you ask for a comparison. Success criteria, constraints, evidence (figures, quotes, regulations) and an `[조직 프로필]` (organization profile) block are recommended. The skill stops to ask only when a required input is missing; everything else is filled with labelled assumptions, and the first page of the report lists the input status and the three inputs that would change the conclusion.
4. **Size** — say "약식으로" (1–3 pages, runs without asking), "표준으로" (5–10 pages) or "정식으로" (up to 15 pages, plan approval first).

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
  audit, D upside, E full objection) — one pass over a one-page brief,
  then a document-based defense verdict (holds / fails / unresolved
  (conditional)) and a final ruling (short-form scale: abbreviated
  C-axis checklist + one steelman pass). No persona role-play or debate rounds —
  one model playing several roles is not independent review; use
  red-team with a different model for that
- Options are scored in one matrix, then cross-checked from finance,
  field and audit viewpoints; only cells that would shift are flagged
  as contested (no averaging of role-played score sheets)
- Evidence is graded on a 4-tier scale ([Tier 1] local/primary
  sources down to [Tier 4] press releases), with confirmed facts and
  assumptions always labeled separately
- Completion criteria, length caps, and report scale are defined up
  front so the process doesn't run indefinitely

## Independent review (red-team)

Version 1.7.0 adds a second skill, **red-team**. A review done in the same conversation by the same model shares the author's reasoning and errors. For important decisions, run the critical review (module 06) **in a new conversation, outside any project, with a different model**:

1. In the original conversation (standard or formal scale), choose **red-team** when asked for the review path. The skill stops after the draft and emits an `[RT-PACKET]`.
2. Open a new conversation outside the project, pick a different model, and paste the whole response with "red-team으로".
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
Formal reports also include a legal/procedure check, comparable cases, total cost (setup, operation, transition, exit), stakeholder impact, and
anticipated Q&A; root-cause requests use a cause table instead of an option matrix.
Reports are saved to `outputs/YYYYMMDD_<topic>_<type>_v1.md` in the working folder.

### Claude.ai (web/desktop/mobile) — upload one file

Download [`dist/problem-solver.zip`](dist/problem-solver.zip) and [`dist/red-team.zip`](dist/red-team.zip) and upload each as-is on the Skills upload screen (do not unzip or re-zip). For a new version, download the zip again and re-upload. In Claude Code, third-party marketplaces do not auto-update by default: open `/plugin` → **Marketplaces**, select `problem-solver`, and choose **Update marketplace** or **Enable auto-update**.

Building the zip yourself:

Zip the folder `plugins/problem-solver/skills/problem-solver/` and upload it on
the Skills screen (the menu path varies by plan and date — see the
[official guide](https://support.claude.com/en/articles/12512180)).

### ChatGPT · Gemini — same zip files

ChatGPT and Gemini read the same SKILL.md format (the Agent Skills standard). Use the `dist/` zips above as they are.

| AI | How |
|---|---|
| ChatGPT | Skills → Create → Upload from your computer, then upload the zip |
| Gemini (web gemini.google.com · Mac app) | Settings → Skills → Upload. If the zip is refused, unzip it and upload the skill folder |
| Gemini CLI | `gemini skills install https://github.com/rjs-zzz/problem-solver.git --path plugins/problem-solver/skills/problem-solver` (for red-team, end the path with `red-team`) |

- To invoke: `@skill-name` in ChatGPT, `/skill-name` in Gemini. Both may also pick the skill on their own when the request matches.
- In the ChatGPT desktop app you can also add `rjs-zzz/problem-solver` under Plugins → Add → Add a marketplace
  (OpenAI documents compatibility with Claude-format marketplaces). Availability on web and mobile varies by plan.
- When moving a document to another company's AI, generalize organization and personal names and leave out confidential originals.
- Menu names and support change with each vendor's updates (as of 2026-11).
- Running red-team in a different company's AI from the one that wrote the draft satisfies R3 (different model).

### See the output before installing

[`examples/01_short-report_교육시스템-교체.md`](examples/01_short-report_교육시스템-교체.md)
shows a complete short-form run: conclusion and request, reframing and
quick diagnosis, a simple ◎/△/× comparison, a short critical review, next steps, and the assumption ledger.

## Structure

```
problem-solver/
├── .claude-plugin/marketplace.json
├── plugins/problem-solver/
│   ├── .claude-plugin/plugin.json
│   └── skills/problem-solver/
│       ├── SKILL.md                    # Workflow control, trigger conditions
│       ├── modules/
│       │   ├── 00_problem-framing.md   # Problem framing (5 Whys, Drucker reframing)
│       │   ├── 01_issue-structuring.md # MECE logic tree decomposition
│       │   ├── 02_root-cause.md        # Kepner-Tregoe root cause
│       │   ├── 03_options.md           # Working Backwards option generation
│       │   ├── 04_decision.md          # Weighted matrix + reversibility test
│       │   ├── 05_reporting.md         # Minto pyramid decision memo
│       │   └── 06_critic-review.md     # Five-axis critical review
│       └── templates/
│           ├── report_short.md         # Short report (1-3 pages)
│           ├── report_full.md          # Standard / deep report (5-15 pages)
│           └── decision_matrix.md      # Weighted decision matrix template
│   └── skills/red-team/                # Independent review in a new conversation / different model
├── examples/                           # Real output samples
├── COMMON_CONTROLS.md
└── tools/sync_common.py
```

## Works Well With — Planning Suite

This skill is built for one thing: a **single conclusion** (a
choice, a go/no-go, a root-cause finding). If what you're actually
working on is a full plan document, or you want one of the
deliverables below, the separate
**[planning-suite-en](https://github.com/rjs-zzz/planning-suite-en)**
repository (P1–P6 + the control skill `planning-orchestrator`, 7
skills total) is the better fit.

| What you want | Which skill |
|---|---|
| A single conclusion (A vs. B, root-cause finding, go/no-go) | **this repository (problem-solver)** |
| Environmental scan (PEST, 3C, VRIO, SWOT) | planning-suite-en's `env-scanning-loop-p1` |
| Goal framework (mission, vision, OKR, KPI) | planning-suite-en's `goal-setting-loop-p2` |
| Strategic-initiative discovery (ERRC, portfolio) | planning-suite-en's `strategy-option-loop-p3` |
| Feasibility review (budget, legal, resource screening) | planning-suite-en's `feasibility-review-loop-p4` |
| Execution roadmap (RACI, milestones, KPI rollout) | planning-suite-en's `roadmap-design-loop-p5` |
| Feedback/monitoring framework | planning-suite-en's `feedback-loop-p6` |
| A full plan document, or 2+ phases needed in sequence | planning-suite-en's `planning-orchestrator` |

The two sets are designed to reference each other — if a
planning-suite-en skill hits a point where it needs a single judgment
call ("which of these options should we pick"), it delegates to this
skill; conversely, if this skill determines a request is really "a
component of a planning document," it points to the matching Phase
skill. Install both and this handoff happens automatically.
The decision comes back as a `[DATA-PS-OUTPUT]` block
(`templates/data_block.md`), so planning-suite inherits assumptions,
Go/No-Go conditions, and the execution outline without re-entry.

## Notes on use

- **Customizing for your organization**: the "Organizational Context
  Checkpoint" section at the end of SKILL.md and each module is
  written generically on purpose. Filling it in with your own
  applicable laws, stakeholder map, and evaluation framework (public
  agency, corporate, hospital, etc.) meaningfully improves accuracy.
- **Korean-language version**: this is the English-language version
  of this skill. A Korean-language version — with output in Korean
  government report format — is maintained as a separate repository:
  [problem-solver](https://github.com/rjs-zzz/problem-solver).

## License

MIT License — free to use, modify, distribute, and use commercially.
Attribution isn't required, but it's appreciated.
