# Industry-Standard Project Audit (Strict & Read-Only)

Run this in a **fresh chat** inside `Academic Projects/` for an unbiased review before submitting or posting on LinkedIn.

## Audit Prompt (Copy & Paste)

```text
Audit `<project-slug>/` strictly against `INDUSTRY_AUDIT.md`.

Constraints:
- READ-ONLY: Do NOT modify, create, or fix any project files.
- VERIFY: Run existing tests/commands safely and inspect real code; never assume something works.
- STRICT: Do NOT soften grades or pass shortcuts. Any shortcut = `NEEDS WORK` or `FAIL`.
- OUTPUT: Use the exact `Audit Report Format` in `INDUSTRY_AUDIT.md`. Every `NEEDS WORK` or `FAIL` item MUST include a copy-paste Fix-and-Teach Prompt that teaches me what was wrong and guides ME to fix it.
```

## Strict Grading Key

- `PASS`: Meets industry baseline with direct evidence (inspected/executed).
- `NEEDS WORK`: Works for class, but below professional/portfolio standard.
- `FAIL`: Broken, inaccurate, incomplete, insecure, unverified, or misleading.

**Overall `PASS` rule:** `0 FAIL` AND `0 blocking NEEDS WORK`. Anything unverified cannot be marked `PASS`.

## Audit Checklist

| # | Category | Required Evidence for `PASS` |
| :- | :------- | :--------------------------- |
| 1 | **Accuracy & Correctness** | Verified outputs; edge cases handled (empty/null/invalid/boundary); no silent exceptions; README metrics match real runs. |
| 2 | **Completeness & E2E Flow** | All stated goals implemented; zero stubs/`TODO`s/dead code; clean setup → run → output from scratch; clear user-facing errors; no junk files. |
| 3 | **Code Quality & Architecture** | Separation of concerns; small readable functions; clear naming; consistent style/types; no duplicated logic or unexplained magic numbers. |
| 4 | **Testing & Verification** | Automated tests cover core logic + key edge cases; pass via one documented command. (Data/ML: reproducible seed, no leakage, baseline comparison.) |
| 5 | **Security, Config & Hygiene** | Zero hardcoded secrets/tokens/passwords; zero hardcoded local paths; pinned deps; proper `.gitignore`; untrusted inputs validated. |
| 6 | **Docs & LinkedIn Readiness** | `README.md` (Problem → Architecture → Stack → Setup → Usage → Results/Visuals → Learnings) understandable in 30s & runnable in <5 min; updated `LEARNING_LOG.md`; honest, hype-free LinkedIn angle. Charts match `REPORT_DESIGN_SYSTEM.md` palette/hygiene. **Only** if `Deliverable Type` in `PROJECT_TRACKER.md` is `Report Required` / `Deck Required`, also verify PDF/Pages typography, layout, no orphan pages, no wrapped/split tables, and zero typos. |

## Required Audit Report Format

```markdown
# Audit Report: [Project Name]
**Date:** YYYY-MM-DD
**Verdict:** PASS (LinkedIn-Ready) | NEEDS WORK | FAIL
**Counts:** X FAIL · Y NEEDS WORK

## Scorecard

| # | Category | Verdict | Evidence |
| :- | :------- | :------ | :------- |
| 1 | Accuracy & Correctness | ... | ... |
| 2 | Completeness & E2E Flow | ... | ... |
| 3 | Code Quality & Architecture | ... | ... |
| 4 | Testing & Verification | ... | ... |
| 5 | Security, Config & Hygiene | ... | ... |
| 6 | Docs & LinkedIn Readiness | ... | ... |

## Findings & Fix-and-Teach Prompts

### [Severity: FAIL | NEEDS WORK] Issue N — [Short Title]
- **Location:** `path/to/file.ext` (line/symbol)
- **Defect:** Exact factual problem observed.
- **Standard Violated:** Industry practice + why it matters.
- **Fix-and-Teach Prompt:**
  > "My industry audit flagged **[Short Title]** in `[path/to/file.ext]`: [1-sentence defect]. Do NOT fix it for me. Assume I'm learning from scratch: explain *what* is wrong and *why* this standard matters in plain English, show a tiny pattern example, then hold my hand through fixing it one small step at a time and verifying with a test."

*(List all FAIL items first, then NEEDS WORK.)*

## Earned Strengths
- 2–4 specific, verified strengths.

## Next Action
- **PASS:** Update `PROJECT_TRACKER.md` (`Audit Result: PASS — YYYY-MM-DD`, `LinkedIn: Ready to Post`) and draft the LinkedIn post.
- **NEEDS WORK / FAIL:** Resolve each Fix-and-Teach Prompt in the project chat, then re-run this audit.
```
