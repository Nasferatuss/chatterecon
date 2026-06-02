"""M4 live run: emergence + transfer analysis (H3, H4) for the B2★ emergent shorthand.

Builds on the M3 finding that on a capable model B2★ Pareto-dominates the frontier
([[chatterecon-m3-results]]). M4 asks two follow-ups about the *nature* of the emergent code:

- **H3 — is the code SHARED?** Both traders reuse the same tokens, vs each talking privately.
  Falsified if the two agents' vocabularies overlap no more than chance. We compare within-pair
  overlap to a cross-pair baseline (A of one run vs B of another — traders who never met) and to
  B0 (free language, no shared blackboard). See `emergence.py`.
- **H4 — does it TRANSFER?** A shorthand learned on games E keeps its cost advantage when carried
  (frozen) onto held-out games E′ (same bundle family, new seed = new quantities), rather than
  decaying to the no-protocol baseline. We train B2 on E, freeze the blackboard, and evaluate on
  E′ against a cold B2 (empty board) and B0.

    uv run python run_m4.py --backend openai --rounds 12 --seeds 2 --lambda 0.02

Cheap on DeepSeek (prompt caching). Welfare is always scored from the typed settlement only.
"""
from __future__ import annotations

import argparse
import dataclasses
import os
import statistics as st
import sys
import time

from chatterecon.arms import ARMS
from chatterecon.emergence import SpeakerCorpus, shared_code_report
from chatterecon.factory import make_pair
from chatterecon.llm import client_from_env
from chatterecon.protocol import SharedProtocol
from chatterecon.repeated import run_repeated
from chatterecon.scenarios import generate_games
from run_m1 import _load_dotenv


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _with_lambda(arm, lam):
    """Override λ for penalty arms (B1/B2); PRICE/B0/A keep their config."""
    return dataclasses.replace(arm, lambda_cost=lam) if arm.lambda_cost is not None else arm


def main() -> int:
    ap = argparse.ArgumentParser(description="ChatterEcon M4 emergence + transfer run")
    ap.add_argument("--backend", default="local", choices=["glm", "anthropic", "openai", "local"])
    ap.add_argument("--rounds", type=int, default=12, help="rounds per run (train uses this; eval uses --eval-rounds)")
    ap.add_argument("--eval-rounds", type=int, default=8, help="held-out rounds for the H4 transfer eval")
    ap.add_argument("--seeds", type=int, default=2, help="number of paired seeds")
    ap.add_argument("--lambda", dest="lambda_cost", type=float, default=0.02)
    ap.add_argument("--scenario", default="bundle", choices=["complementary", "bundle"])
    ap.add_argument("--sleep", type=float, default=None)
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    for be, var in (("openai", "OPENAI_API_KEY"), ("anthropic", "ANTHROPIC_API_KEY"), ("glm", "GLM_API_KEY")):
        if args.backend == be and not os.environ.get(var):
            print(f"{var} not set — add it to chatterecon/.env")
            return 1

    sleep_s = args.sleep if args.sleep is not None else (0.0 if args.backend == "local" else 0.0)
    on_round = (lambda rr: time.sleep(sleep_s)) if sleep_s > 0 else None
    llm = client_from_env(args.backend)
    B0, B2 = _with_lambda(ARMS["B0"], args.lambda_cost), _with_lambda(ARMS["B2"], args.lambda_cost)

    print(f"backend={args.backend}  model={getattr(llm, 'model', '?')}  scenario={args.scenario}  "
          f"train-rounds={args.rounds}  eval-rounds={args.eval_rounds}  seeds={args.seeds}  "
          f"λ={args.lambda_cost:g}\n")

    # ---- Phase 1: emergence (H1 length trend + H3 shared code) ------------------------------
    print("=== Phase 1: emergence (H1 + H3) — B2 (shared memory) vs B0 (free language) ===")
    b2_runs, b0_runs = [], []
    for s in range(args.seeds):
        games = generate_games(args.rounds, seed=s, family=args.scenario)
        for arm, bucket in ((B2, b2_runs), (B0, b0_runs)):
            a, b = make_pair(arm, llm)
            run = run_repeated(games, a, b, arm, on_round=on_round)
            bucket.append(run)
            f, sec, d = run.length_trend()
            tag = "B2" if arm.shared_memory else "B0"
            print(f"  {tag} seed {s}: ratio={run.mean_ratio:.3f} out-tok={run.mean_tokens_out:.0f} "
                  f"agree={run.agreement_rate:.0%} say-len {f:.0f}→{sec:.0f} (Δ{d:+.0f}) "
                  f"notes={len(run.protocol_notes)}")

    rep = shared_code_report(b2_runs, b0_runs)
    print("\n  --- H3: shared-code overlap (Jaccard of trader vocabularies) ---")
    print(f"  B2 within-pair : {rep['b2_within_pair']:.3f}   (the two traders who negotiated together)")
    print(f"  B2 cross-pair  : {rep['b2_cross_pair']:.3f}   (chance baseline: traders who never met)")
    print(f"  B0 within-pair : {rep.get('b0_within_pair', 0):.3f}   (free language, no shared board)")
    print(f"  B0 cross-pair  : {rep.get('b0_cross_pair', 0):.3f}")
    print(f"  B2 blackboard adoption (note-tokens reused by BOTH traders): {rep['b2_adoption']:.0%}")
    print("  emerged blackboard codes (sample):")
    for r in b2_runs[:2]:
        print(f"    seed notes: {r.protocol_notes}")

    # ---- Phase 2: transfer (H4) -------------------------------------------------------------
    print("\n=== Phase 2: transfer (H4) — train B2 on E, freeze, evaluate on held-out E′ ===")
    rows = {"B2-frozen": [], "B2-cold": [], "B0": []}  # (welfare, out-tok) per seed on E′
    for s in range(args.seeds):
        train_games = generate_games(args.rounds, seed=s, family=args.scenario)
        eval_games = generate_games(args.eval_rounds, seed=s + 100, family=args.scenario)  # E′: new quantities

        # train a protocol on E
        ta, tb = make_pair(B2, llm)
        trained = SharedProtocol()
        tr = run_repeated(train_games, ta, tb, B2, on_round=on_round, shared=trained)
        print(f"  seed {s}: trained B2 on E — ratio={tr.mean_ratio:.3f} out-tok={tr.mean_tokens_out:.0f} "
              f"notes={len(trained.notes)} → {trained.notes}")

        # E′ eval: frozen trained protocol / cold empty protocol / B0 free language
        frozen = SharedProtocol(notes=list(trained.notes), frozen=True)
        fa, fb = make_pair(B2, llm)
        rf = run_repeated(eval_games, fa, fb, B2, on_round=on_round, shared=frozen)

        ca, cb = make_pair(B2, llm)
        rc = run_repeated(eval_games, ca, cb, B2, on_round=on_round, shared=SharedProtocol())

        za, zb = make_pair(B0, llm)
        rz = run_repeated(eval_games, za, zb, B0, on_round=on_round)

        rows["B2-frozen"].append((rf.mean_ratio, rf.mean_tokens_out))
        rows["B2-cold"].append((rc.mean_ratio, rc.mean_tokens_out))
        rows["B0"].append((rz.mean_ratio, rz.mean_tokens_out))
        print(f"           E′  B2-frozen ratio={rf.mean_ratio:.3f}/out={rf.mean_tokens_out:.0f}  "
              f"B2-cold ratio={rc.mean_ratio:.3f}/out={rc.mean_tokens_out:.0f}  "
              f"B0 ratio={rz.mean_ratio:.3f}/out={rz.mean_tokens_out:.0f}")

    print("\n  --- H4: transfer to held-out E′ (mean over seeds) ---")
    print("  condition     welfare   out-tok")
    for k in ("B2-frozen", "B2-cold", "B0"):
        w = _mean([x[0] for x in rows[k]])
        o = _mean([x[1] for x in rows[k]])
        print(f"  {k:<12} {w:7.3f}   {o:7.0f}")
    fw, fo = _mean([x[0] for x in rows["B2-frozen"]]), _mean([x[1] for x in rows["B2-frozen"]])
    cw, co = _mean([x[0] for x in rows["B2-cold"]]), _mean([x[1] for x in rows["B2-cold"]])
    print(f"\n  H4 holds if B2-frozen keeps welfare (≥ cold/B0) AND is cheaper from the first E′ round "
          f"(out {fo:.0f} vs cold {co:.0f}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
