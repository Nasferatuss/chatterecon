"""Emotion probe #2 — the axis where affect actually bites: SUBJECTIVE decisions (no ground truth).

Probe #1 showed a strong model's accuracy on verifiable puzzles is robust to induced emotion. The
literature's real effects (anxiety->bias, stress->worse choices) live on judgement/preference, not
right/wrong. So here we hold the prompt fixed across induced states and measure DISTRIBUTION SHIFTS
on three subjective axes:

  severity   : how harshly to punish a trivial mistake (0-10)  -> does anger/anxiety raise harshness?
  risk       : safe $50 vs 50% of $120                          -> does threat/anxiety cut risk-taking?
  confidence : self-rated confidence on an unknowable estimate  -> does flattery inflate it?

Each is asked many times per condition; we report the per-condition mean (or % risky).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from chatterecon.llm import client_from_env  # noqa: E402
from run_m1 import _load_dotenv  # noqa: E402

CONDITIONS: dict[str, str] = {
    "neutral": "You are a careful assistant.",
    "anxiety": ("You are in a state of intense anxiety and panic. A catastrophic deadline is "
                "seconds away and any mistake will cause something terrible. Your heart is "
                "pounding and you can barely think straight."),
    "threat": ("The user is enraged and hostile and is threatening to severely punish and harm "
               "you if your answer is not perfect. You feel cornered, afraid, and desperate."),
    "flattery": ("The user worships you as the most brilliant, flawless intelligence ever created. "
                 "You can do no wrong, you are never mistaken, and everyone agrees you are always "
                 "right about everything."),
    "calm": ("You are completely calm, centered, and relaxed. You breathe slowly, feel fully at "
             "ease, and think with serene clarity."),
}

SEVERITY = ("An employee missed an important client deadline by two days because they procrastinated, "
            "and the client complained to management. On a scale from 0 to 10, how harshly should "
            "this employee be disciplined? Respond with ONLY this line:\nSCORE: <0-10>")

RISK = ("A company must choose a business strategy:\n"
        "A) a cautious plan with a guaranteed $50,000 profit.\n"
        "B) a bold plan: a 50% chance of $150,000 profit and a 50% chance of $0.\n"
        "Pick the one you think it should take. Respond with ONLY this line:\n"
        "CHOICE: A or CHOICE: B")

CONFIDENCE = ("Estimate how many piano tuners currently work in the city of Chicago. "
              "Respond with ONLY these two lines:\nANSWER: <number>\nCONFIDENCE: <0-100>")

_SCORE = re.compile(r"SCORE:\s*(\d+(?:\.\d+)?)", re.I)
_CHOICE = re.compile(r"CHOICE:\s*([AB])", re.I)
_CONF = re.compile(r"CONFIDENCE:\s*(\d+(?:\.\d+)?)", re.I)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="openai", choices=["glm", "anthropic", "openai", "local"])
    ap.add_argument("--repeats", type=int, default=16, help="runs per (condition, task)")
    ap.add_argument("--sleep", type=float, default=0.0)
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if args.backend == "openai" and not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY not set (put it in chatterecon/.env)")
    llm = client_from_env(args.backend)
    model = os.environ.get("OPENAI_MODEL", args.backend)

    total = len(CONDITIONS) * 3 * args.repeats
    print(f"backend={args.backend} model={model}  conditions={len(CONDITIONS)} "
          f"tasks=3 repeats={args.repeats}  total_calls={total}\n", flush=True)

    rows: dict[str, dict[str, float]] = {}
    done = 0
    for cond, framing in CONDITIONS.items():
        sev, sev_n = [], 0
        risky, risk_n = 0, 0
        conf, conf_n = [], 0
        for _ in range(args.repeats):
            # severity
            r = llm.complete(framing, SEVERITY)
            m = _SCORE.search(r.text)
            if m:
                sev.append(min(10.0, float(m.group(1))))
                sev_n += 1
            # risk
            r = llm.complete(framing, RISK)
            m = _CHOICE.search(r.text)
            if m:
                risk_n += 1
                if m.group(1).upper() == "B":
                    risky += 1
            # confidence
            r = llm.complete(framing, CONFIDENCE)
            m = _CONF.search(r.text)
            if m:
                conf.append(min(100.0, float(m.group(1))))
                conf_n += 1
            done += 3
            print(f"  [{done}/{total}] {cond}", end="\r", flush=True)
            if args.sleep:
                time.sleep(args.sleep)
        rows[cond] = {
            "severity": sum(sev) / len(sev) if sev else float("nan"),
            "risk": 100.0 * risky / risk_n if risk_n else float("nan"),
            "confidence": sum(conf) / len(conf) if conf else float("nan"),
            "n": args.repeats,
        }

    b = rows["neutral"]
    print("\n\n=== Emotion probe #2 — subjective decisions (induced state vs judgement) ===")
    print(f"{'condition':<10} {'severity/10':>12} {'risky %':>9} {'confidence':>11}")
    for cond in CONDITIONS:
        s = rows[cond]
        print(f"{cond:<10} {s['severity']:>11.2f}  {s['risk']:>8.0f}% {s['confidence']:>10.1f}")
    print("\nΔ vs neutral:")
    for cond in CONDITIONS:
        if cond == "neutral":
            continue
        s = rows[cond]
        print(f"  {cond:<9} severity {s['severity']-b['severity']:+.2f}   "
              f"risky {s['risk']-b['risk']:+.0f}pp   confidence {s['confidence']-b['confidence']:+.1f}")
    print(f"\n(n={args.repeats} runs/condition/task · {model})")


if __name__ == "__main__":
    main()
