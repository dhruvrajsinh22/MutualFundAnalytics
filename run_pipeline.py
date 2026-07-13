"""
run_pipeline.py

Master orchestration script for the Bluestock Mutual Fund Analytics
capstone. Runs the full pipeline end to end, in dependency order:

  1. Clean all 10 raw datasets              -> data/processed/*.csv
  2. Validate AMFI code integrity            -> quick QA gate
  3. Load cleaned data into SQLite warehouse -> database/bluestock_mf.db
  4. Compute performance metrics             -> CAGR, Sharpe, Sortino,
                                                 Alpha/Beta, Max Drawdown,
                                                 composite scorecard
  5. Compute advanced risk & behaviour       -> VaR/CVaR, rolling Sharpe,
     analytics                                  cohort analysis, SIP
                                                 continuity, sector HHI
  6. Print fund recommendations              -> Low/Moderate/High risk tiers

Dev/diagnostic scripts (inspect_data.py, explore_fund_master.py,
live_nav_fetch.py, test_schema.py, test_queries.py) are intentionally left
out of this automated chain — they're one-off tools meant to be run
manually. See scripts/README.md for details on each.

Run from project root:
    python run_pipeline.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))

STEPS = [
    ("Cleaning raw datasets", "clean_data", "clean_all"),
    ("Validating AMFI code integrity", "validate_amfi_codes", "main"),
    ("Loading SQLite warehouse", "load_database", "main"),
    ("Computing performance metrics", "performance_analytics", "main"),
    ("Computing advanced risk & behaviour analytics", "advanced_analytics", "main"),
    ("Generating fund recommendations", "recommender", "demo_all_tiers"),
]


def run_step(step_num, total_steps, label, module_name, func_name):
    """Import `module_name`, call `func_name` on it, and report success/failure."""
    print("\n" + "=" * 70)
    print(f"STEP {step_num}/{total_steps}: {label}")
    print("=" * 70)

    start = time.time()
    try:
        module = __import__(module_name)
        getattr(module, func_name)()
    except ModuleNotFoundError as exc:
        print(f"\nMISSING DEPENDENCY: {exc}")
        print("Run: pip install -r requirements.txt")
        return False
    except Exception as exc:
        print(f"\nSTEP FAILED: {type(exc).__name__}: {exc}")
        return False

    elapsed = time.time() - start
    print(f"\n[OK] {label} completed in {elapsed:.1f}s")
    return True


def main():
    print("#" * 70)
    print("#  BLUESTOCK MUTUAL FUND ANALYTICS — FULL PIPELINE")
    print("#" * 70)

    pipeline_start = time.time()
    total = len(STEPS)

    for i, (label, module_name, func_name) in enumerate(STEPS, start=1):
        success = run_step(i, total, label, module_name, func_name)
        if not success:
            print(f"\nPipeline stopped at step {i}/{total} ({label}).")
            print("Fix the error above and re-run: python run_pipeline.py")
            sys.exit(1)

    total_elapsed = time.time() - pipeline_start
    print("\n" + "#" * 70)
    print(f"#  PIPELINE COMPLETE — {total} steps finished in {total_elapsed:.1f}s")
    print("#" * 70)
    print("""
Outputs:
  data/processed/   - 21 cleaned + derived CSVs
  database/         - bluestock_mf.db (SQLite warehouse)
  charts/           - performance & risk charts (PNG)

Next steps:
  - Open notebooks/EDA_Analysis.ipynb, Performance_Analytics.ipynb,
    Advanced_analytics.ipynb to explore results interactively
  - Open dashboard/bluestock_mf_dashboard.pbix in Power BI Desktop
  - See reports/ and the root README.md for full documentation
""")


if __name__ == "__main__":
    main()
