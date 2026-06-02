"""M2 live run: the same two GLM agents play N repeated rounds under one arm (B0/B1/B2), with
λ token penalty and (for B2) a shared protocol blackboard. Prints per-round results and the
aggregate (welfare, cost) frontier point + the H1 message-length trend.

    # cloud (GLM, on the Mac):
    export GLM_API_KEY=...                                   # never commit
    uv run python run_m2.py --arm B2 --rounds 5

    # local (Ollama on the RTX 4070, no key / no rate limit — best for bulk sweeps):
    uv run python run_m2.py --backend local --arm B2 --rounds 20 --sleep 0

Backends are interchangeable (both OpenAI-compatible). Cloud GLM's free tier rate-limits rapid
serial calls (429), so ``--sleep`` paces between rounds there; the local backend has no limit, so
pass ``--sleep 0``. Compare arms by running B0/B1/B2 in turn and reading mean ratio vs mean tokens
(H2). See LOCAL_SETUP.md to stand up the local backend.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import replace

from chatterecon.arms import ARMS
from chatterecon.factory import make_pair
from chatterecon.llm import client_from_env
from chatterecon.repeated import run_repeated
from chatterecon.scenarios import generate_games
from run_m1 import _load_dotenv  # reuse the M1 .env loader


def main() -> int:
    ap = argparse.ArgumentParser(description="ChatterEcon M2 live run")
    ap.add_argument("--backend", default="glm", choices=["glm", "anthropic", "openai", "local"],
                    help="glm/anthropic/openai = cloud (need API key); local = Ollama on the GPU (no key)")
    ap.add_argument("--arm", default="B2", choices=["PRICE", "B0", "B1", "B2", "A"],
                    help="arm: B0/B1/B2 (M2) or PRICE/A baselines (M3); default B2")
    ap.add_argument("--rounds", type=int, default=3, help="number of repeated rounds")
    ap.add_argument("--seed", type=int, default=0, help="game-generator seed (reproducible)")
    ap.add_argument("--scenario", default="complementary", choices=["complementary", "bundle"],
                    help="game family: complementary (2-item) or bundle (6-item, recurring structure)")
    ap.add_argument("--sleep", type=float, default=None,
                    help="seconds to pause between rounds (default: 2 for glm, 0 for local)")
    ap.add_argument("--lambda", dest="lambda_cost", type=float, default=None,
                    help="override the arm's λ token penalty (for λ-grid calibration; "
                         "ignored for arms where λ is N/A like PRICE/A)")
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if args.backend == "glm" and not os.environ.get("GLM_API_KEY"):
        print("GLM_API_KEY not set. Export your GLM key first (never committed):\n"
              "  export GLM_API_KEY=...   # optional: GLM_BASE_URL, GLM_AGENT_MODEL\n"
              "  (or use the local backend: --backend local — see LOCAL_SETUP.md)")
        return 1

    sleep_s = args.sleep if args.sleep is not None else (0.0 if args.backend == "local" else 2.0)
    arm = ARMS[args.arm]
    if args.lambda_cost is not None and arm.lambda_cost is not None:
        arm = replace(arm, lambda_cost=args.lambda_cost)
    llm = client_from_env(args.backend)
    games = generate_games(args.rounds, seed=args.seed, family=args.scenario)
    a, b = make_pair(arm, llm)

    print(f"backend={args.backend}  model={llm.model}  arm={arm.name} (λ={arm.lambda_cost}, "
          f"shared_memory={arm.shared_memory})  scenario={args.scenario}  rounds={args.rounds}")
    print(f"  {arm.note}\n")

    def show(rr):
        ep = rr.episode
        print(f"  round {rr.index}: ratio={ep.ratio:.3f} tokens={ep.tokens_in + ep.tokens_out} "
              f"net={rr.net_payoff:.2f} agreed={ep.agreed} say-len={rr.avg_say_chars:.0f}")
        if sleep_s > 0 and rr.index < args.rounds - 1:
            time.sleep(sleep_s)

    run = run_repeated(games, a, b, arm, on_round=show)
    print("\n" + run.summary())
    if run.protocol_notes:
        print("shared protocol notebook (final):")
        for n in run.protocol_notes:
            print(f"  - {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
