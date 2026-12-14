# Pramaan (Quantlab) — Submission-Ready Checklist
Date verified: 2026-12-14 · GTU DI05000341 · Deadline per AGENTS.md: 2026-10-26 10:30 IST (already past in repo timeline — confirm new department date)

## ✅ Verified by execution (this session)
- Fresh venv: Python 3.12 (via uv) `pip install -e ".[dev,api,build]"` OK. NOTE: system Python 3.14 FAILS — `numpy<2` pin has no 3.14 wheel / needs Python.h. Use 3.12.
- `pytest -q` → **73 passed** (1 Starlette deprecation warning). Initially 72/73: `test_frontend_workstation_serving` failed 404 because `frontend/out/` (gitignored build artifact) was absent — fixed by building frontend.
- `ruff check src tests` → 4 errors in `src/cli.py`, fixed (`--fix`, import sort only) → All checks passed.
- `npm run build` (frontend) → Next.js 15.1.0, 6/6 static pages, `frontend/out/index.html` produced.
- API smoke: `python -m src.api.main` → `/health` 200 healthy (py3.12.16, numpy 1.26.4, pandas 2.3.3), `/strategies` lists SMA etc., `/` 200.
- Reports rebuilt with tectonic (no pdflatex on this machine): Team / Aayush / Meet copies in `docs/` — distinct MD5s, 4.6 MB each.
- Presentation: `Pramaan_Presentation.pptx` = 10 slides (python-pptx inspection). Rebuild script needs `chromium` (absent here) — existing pptx/pdf kept as-is.
- Page counts / visual QA: not re-checked this session (pdftotext not run).

## 📦 SUBMISSION_BUNDLE/ (ready to zip & submit)
Pramaan_Report_Team.pdf · ..._Aayush_Avinash_Bankar.pdf · ..._Meet_Jayeshbhai_Patel.pdf ·
Pramaan_Presentation.pptx/.pdf · SUBMISSION_REPORT.pdf · QuantLab_Thesis.pdf ·
QuantLab_Completion_Report.pdf · DI05000341.pdf · experiments/ (experiment_log.csv,
oos_decay.csv, sweep_results/returns.csv, sweep_summary.json, pbo.json, PROVENANCE.json) ·
SHA256SUMS.txt

Headline numbers (from experiments/, do not hand-edit): 133-config sweep, PBO 0.6000
95% CI [0.4444, 0.7333] (45 CPCV paths), baseline SMA(20,50) Sharpe 0.5266.

## ⚠️ Known gaps (honest — fix before final submit if time)
1. `docs/QuantLab_Thesis.tex`, `docs/Master_Report.tex`, `SUBMISSION_REPORT.tex` FAIL under tectonic (missing TeX packages) — their committed PDFs are kept unchanged. Rebuild only with full TeX Live/pdflatex.
2. Presentation rebuild needs chromium: `scripts/build_presentation.py` → FileNotFoundError here.
3. `start.sh`/`requirements.txt` on py3.14 will fail (see Python note above) — pin/sticky to 3.12 in instructions.

## ▶️ What YOU must do
1. **You/Aayush+Meet (human):** Check department/college name, enrollment, guide signature, certificate & declaration pages in the 3 Pramaan PDFs — sign the printed copies. Confirm which copy your department wants (Team vs per-member) and page/size limits. Verify report date/deadline (AGENTS.md says 2026-10-26, already passed — get the actual current deadline).
2. **You:** `cd Quantlab && zip -r ../Pramaan_Submission_DI05000341.zip SUBMISSION_BUNDLE` (or upload folder to portal), keep a pen-drive + cloud copy per AGENTS.md §9.
3. **You (viva):** Rehearse demo: `uv venv --python 3.12 .venv && uv pip install -e ".[dev,api]" && python -m src.api.main` → open http://127.0.0.1:8000/ — run SMA(20,50), show Profit Mirage (costs on/off), DSR/PBO verdict (0 of 133 configs DSR≥0.95 — negative result is the finding), Statutory Tollgate. Record 90-sec video backup (HUMAN-ONLY per ledger PRM-VER-117).
4. **You:** Cross-defense — each member demos the other's part (Aayush: engine/API; Meet: frontend/report).
5. Optional: `git add -A && git commit -m "submission: rebuild reports, fix ruff, bundle" && git push` — not done automatically; review `git status` first (frontend/out & node_modules are gitignored).
