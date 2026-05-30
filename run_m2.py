"""M2 live run: the same two GLM agents play N repeated rounds under one arm (B0/B1/B2), with
λ token penalty and (for B2) a shared protocol blackboard. Prints per-round results and the
aggregate (welfare, cost) frontier point + the H1 message-length trend.

    export GLM_API_KEY=...                       # never commit
    uv run python run_m2.py --arm B2 --rounds 5  # default arm B2, 3 rounds

Free-tier note: GLM's free tier rate-limits rapid serial calls (429). ``--sleep`` paces BETWEEN
rounds; GLMClient already retries/backs-off within a round. For real k-run variance sweeps use a
paid balance or a local model on the GPU (see the wiki). Compare arms by running B0/B1/B2 in turn
and reading mean ratio vs mean tokens (H2).
"""
from __future__ import annotations

import argparse
import os
import sys
import time

from chatterecon.arms import ARMS
from chatterecon.llm import GLMClient
from chatterecon.protocol_agent import ProtocolAgent
from chatterecon.repeated import run_repeated
from chatterecon.scenarios import generate_games
from run_m1 import _load_dotenv  # reuse the M1 .env loader


def main() -> int:
    ap = argparse.ArgumentParser(description="ChatterEcon M2 live run")
    ap.add_argument("--arm", default="B2", choices=["B0", "B1", "B2"],
                    help="experimental arm (default B2: penalty + shared memory)")
    ap.add_argument("--rounds", type=int, default=3, help="number of repeated rounds")
    ap.add_argument("--seed", type=int, default=0, help="game-generator seed (reproducible)")
    ap.add_argument("--sleep", type=float, default=2.0, help="seconds to pause between rounds")
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if not os.environ.get("GLM_API_KEY"):
        print("GLM_API_KEY not set. Export your GLM key first (never committed):\n"
              "  export GLM_API_KEY=...   # optional: GLM_BASE_URL, GLM_AGENT_MODEL")
        return 1

    arm = ARMS[args.arm]
    llm = GLMClient.from_env()
    games = generate_games(args.rounds, seed=args.seed)
    a = ProtocolAgent("A", llm, arm)
    b = ProtocolAgent("B", llm, arm)

    print(f"model={llm.model}  arm={arm.name} (λ={arm.lambda_cost}, "
          f"shared_memory={arm.shared_memory})  rounds={args.rounds}")
    print(f"  {arm.note}\n")

    def show(rr):
        ep = rr.episode
        print(f"  round {rr.index}: ratio={ep.ratio:.3f} tokens={ep.tokens_in + ep.tokens_out} "
              f"net={rr.net_payoff:.2f} agreed={ep.agreed} say-len={rr.avg_say_chars:.0f}")
        if args.sleep > 0 and rr.index < args.rounds - 1:
            time.sleep(args.sleep)

    run = run_repeated(games, a, b, arm, on_round=show)
    print("\n" + run.summary())
    if run.protocol_notes:
        print("shared protocol notebook (final):")
        for n in run.protocol_notes:
            print(f"  - {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
