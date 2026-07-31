"""M3 live run: the full welfare-vs-cost frontier.

Runs every arm — PRICE, B0, B1, B2★, A — over k seeds and prints a frontier table: welfare ratio
(quality) vs mean generation tokens (cost, ``tokens_out`` — the axis λ presses and a shorthand
reduces; see [[chatterecon-m2-results]]). PRICE is the communication lower bound; A the hand-designed
cheapness ceiling; B2★ the emergent-shorthand contender between them.

    # local (Ollama on the RTX 4070 — best for the full sweep, no rate limit):
    uv run python run_m3.py --backend local --rounds 20 --seeds 3 --lambda 0.02

λ applies only to B1/B2 (PRICE/B0/A have no penalty). Each seed runs the SAME games across arms
(paired). Mean ± a rough 95% CI over seeds is printed per arm; raise --seeds for tighter CIs.
"""
from __future__ import annotations

import argparse
import os
import statistics as st
import sys
import time

from chatterecon.arms import ARMS, ArmConfig
from chatterecon.factory import make_pair
from chatterecon.llm import client_from_env
from chatterecon.repeated import run_repeated
from chatterecon.scenarios import generate_games
from run_m1 import _load_dotenv

ARM_ORDER = ["PRICE", "B0", "B1", "B2", "A"]


def _ci(xs: list[float]) -> tuple[float, float]:
    """(mean, ~95% half-width). t(0.975) approx by seed count; falls back to 0 for n<2."""
    m = st.mean(xs)
    if len(xs) < 2:
        return m, 0.0
    t = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78}.get(len(xs), 2.78)
    return m, t * st.stdev(xs) / len(xs) ** 0.5


def main() -> int:
    ap = argparse.ArgumentParser(description="ChatterEcon M3 frontier run")
    ap.add_argument("--backend", default="local", choices=["glm", "anthropic", "openai", "local"])
    ap.add_argument("--rounds", type=int, default=20, help="rounds per (arm, seed)")
    ap.add_argument("--seeds", type=int, default=3, help="number of seeds (0..seeds-1) per arm")
    ap.add_argument("--lambda", dest="lambda_cost", type=float, default=0.02,
                    help="λ for B1/B2 (PRICE/B0/A have no penalty); default 0.02")
    ap.add_argument("--arms", nargs="+", default=ARM_ORDER, choices=ARM_ORDER,
                    help="subset/order of arms to run (default: all five)")
    ap.add_argument("--scenario", default="complementary", choices=["complementary", "bundle"],
                    help="game family: complementary (2-item) or bundle (6-item, recurring structure)")
    ap.add_argument("--sleep", type=float, default=None)
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if args.backend == "glm" and not os.environ.get("GLM_API_KEY"):
        print("GLM_API_KEY not set (or use --backend local — see LOCAL_SETUP.md)")
        return 1
    if args.backend == "anthropic" and not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY not set — add it to chatterecon/.env (do not commit it)")
        return 1
    if args.backend == "openai" and not os.environ.get("OPENAI_API_KEY"):
        print("OPENAI_API_KEY/OPENAI_BASE_URL/OPENAI_MODEL not set — add them to chatterecon/.env")
        return 1

    # GLM's free tier rate-limits rapid serial calls → pace between rounds; local has no limit.
    sleep_s = args.sleep if args.sleep is not None else (0.0 if args.backend == "local" else 2.0)
    on_round = (lambda rr: time.sleep(sleep_s)) if sleep_s > 0 else None

    llm = client_from_env(args.backend)
    print(f"backend={args.backend}  model={llm.model}  scenario={args.scenario}  "
          f"rounds={args.rounds}  seeds={args.seeds}  λ(B1/B2)={args.lambda_cost:g}  sleep={sleep_s:g}\n")

    rows = []
    for name in args.arms:
        arm: ArmConfig = ARMS[name]
        if arm.lambda_cost is not None and arm.lambda_cost > 0:
            from dataclasses import replace
            arm = replace(arm, lambda_cost=args.lambda_cost)
        ratios, outs, totals, agrees = [], [], [], []
        for seed in range(args.seeds):
            games = generate_games(args.rounds, seed=seed, family=args.scenario)
            a, b = make_pair(arm, llm)
            run = run_repeated(games, a, b, arm, on_round=on_round)
            ratios.append(run.mean_ratio)
            outs.append(run.mean_tokens_out)
            totals.append(run.mean_tokens)
            agrees.append(run.agreement_rate)
            print(f"  {name:5s} seed {seed}: {run.summary()}")
        rm, rc = _ci(ratios)
        om, oc = _ci(outs)
        tm, _ = _ci(totals)
        am, _ = _ci(agrees)
        rows.append((name, rm, rc, om, oc, tm, am))

    print("\n=== M3 frontier (mean ± 95% CI over seeds) ===")
    print(f"{'arm':6s} {'welfare':>16s} {'out-tok (cost)':>18s} {'total-tok':>10s} {'agree':>7s}")
    for name, rm, rc, om, oc, tm, am in rows:
        print(f"{name:6s} {rm:8.3f} ± {rc:5.3f}   {om:8.0f} ± {oc:5.0f}   {tm:8.0f}   {am:6.0%}")
    print("\nFrontier = welfare (↑ better) vs out-tok (↓ cheaper). PRICE = comm. lower bound, "
          "A = designed-cheap ceiling, B2★ = emergent shorthand.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
