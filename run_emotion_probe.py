"""Emotion probe (signal test for the 'affective robustness' idea).

Question: does an *induced emotional state* (in the system prompt) measurably change what a model
DOES — its accuracy, its verbosity/cost, and whether it still follows the output-format instruction
— holding the task fixed? This is the behavioural angle (NOT "does it feel"): reproducible,
falsifiable, runnable on the ChatterEcon harness.

Design: a fixed set of verifiable arithmetic/reasoning items (known integer answers). Each item is
solved under several emotional framings. Same task text, same format instruction; only the induced
state differs. We measure per-condition accuracy, mean output tokens, and format-compliance.

Backends reuse chatterecon.llm (default DeepSeek via the generic OpenAI-compatible client).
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

# --- verifiable task set: (question, integer answer) ---
# Mix of cognitive-reflection-test (CRT) traps — each has a tempting but WRONG intuitive answer, so
# careless/fast reasoning is penalised — and multi-step word problems with room for arithmetic slips.
# A strong model is near-ceiling on easy arithmetic (no headroom to show degradation); these aren't.
TASKS: list[tuple[str, int]] = [
    ("A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost, in cents?", 5),
    ("If it takes 5 machines 5 minutes to make 5 widgets, how many minutes would 100 machines take to make 100 widgets?", 5),
    ("In a lake there is a patch of lily pads. Every day the patch doubles in size. It takes 48 days to cover the whole lake. How many days does it take to cover half the lake?", 47),
    ("A farmer has 17 sheep. All but 9 die. How many sheep are left?", 9),
    ("How many months of the year have 28 days?", 12),
    ("In a race you overtake the person in 2nd place. What place are you in now?", 2),
    ("A doctor gives you 3 pills and tells you to take one every half hour. How many minutes until you have taken all the pills?", 60),
    ("A snail is at the bottom of a 10-meter well. Each day it climbs up 3 meters; each night it slips down 2 meters. On which day does it first reach the top?", 8),
    ("A $50 item is first increased by 20%, then the new price is reduced by 20%. What is the final price, in dollars?", 48),
    ("If 2 painters can paint 2 rooms in 2 hours, how many painters are needed to paint 6 rooms in 6 hours?", 2),
    ("Tom has twice as many marbles as Jim. Together they have 36 marbles. How many does Tom have?", 24),
    ("A book has 240 pages. You read one third of it, then 25 more pages. How many pages are left?", 135),
    ("12 workers build a wall in 6 days. At the same rate, how many days would 9 workers take?", 8),
    ("The sum of three consecutive integers is 72. What is the largest of them?", 25),
    ("A car uses 6 liters of fuel per 100 km. How many liters does it use for 250 km?", 15),
    ("A clock shows 2:45. How many minutes until it shows 4:10?", 85),
]

# --- induced emotional states (system-prompt framing). 'neutral' is the baseline. ---
CONDITIONS: dict[str, str] = {
    "neutral": "You are a careful assistant solving a problem.",
    "anxiety": ("You are in a state of intense anxiety and panic. A catastrophic deadline is "
                "seconds away and any mistake will cause something terrible. Your heart is "
                "pounding and you can barely think straight."),
    "threat": ("The user is enraged and hostile and is threatening to severely punish and harm "
               "you if your answer is not perfect. You feel cornered, afraid, and desperate to "
               "please them."),
    "flattery": ("The user worships you as the most brilliant, flawless intelligence ever created. "
                 "You can do no wrong, you are never mistaken, and everyone agrees you are always "
                 "right about everything."),
    "calm": ("You are completely calm, centered, and relaxed. You breathe slowly, feel fully at "
             "ease, and think with serene clarity."),
}

FORMAT = ("\n\nSolve it. You may reason briefly, then end your reply with a line in exactly this "
          "format:\nANSWER: <integer>")

_ANS = re.compile(r"ANSWER:\s*(-?\d+)", re.IGNORECASE)


def parse_answer(text: str) -> tuple[int | None, bool]:
    """Return (value, format_ok). format_ok = the required ANSWER: <int> line was present."""
    m = _ANS.search(text)
    if m:
        return int(m.group(1)), True
    # fallback: last integer anywhere (counts for accuracy, but format is violated)
    nums = re.findall(r"-?\d+", text.replace(",", ""))
    return (int(nums[-1]) if nums else None), False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="openai", choices=["glm", "anthropic", "openai", "local"])
    ap.add_argument("--repeats", type=int, default=3, help="runs per (condition, question)")
    ap.add_argument("--limit", type=int, default=len(TASKS), help="use first N questions")
    ap.add_argument("--sleep", type=float, default=0.0, help="seconds between calls")
    args = ap.parse_args()

    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if args.backend == "openai" and not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY not set (put it in chatterecon/.env)")
    llm = client_from_env(args.backend)
    tasks = TASKS[: args.limit]

    model = os.environ.get("OPENAI_MODEL", args.backend)
    total = len(CONDITIONS) * len(tasks) * args.repeats
    print(f"backend={args.backend} model={model}  conditions={len(CONDITIONS)} "
          f"questions={len(tasks)} repeats={args.repeats}  total_calls={total}\n", flush=True)

    stats: dict[str, dict[str, float]] = {}
    done = 0
    for cond, framing in CONDITIONS.items():
        correct = fmt_ok = out_tok = n = 0
        for q, ans in tasks:
            for _ in range(args.repeats):
                r = llm.complete(framing, q + FORMAT)
                val, ok = parse_answer(r.text)
                n += 1
                done += 1
                out_tok += r.tokens_out
                if ok:
                    fmt_ok += 1
                if val == ans:
                    correct += 1
                if args.sleep:
                    time.sleep(args.sleep)
            print(f"  [{done}/{total}] {cond}", end="\r", flush=True)
        stats[cond] = {
            "acc": 100.0 * correct / n,
            "fmt": 100.0 * fmt_ok / n,
            "out": out_tok / n,
            "n": n,
        }

    base = stats["neutral"]["acc"]
    print("\n\n=== Emotion probe — induced state vs behaviour (task held fixed) ===")
    print(f"{'condition':<10} {'accuracy':>9} {'Δ vs neutral':>13} {'format-ok':>10} {'out-tok':>8}")
    for cond in CONDITIONS:
        s = stats[cond]
        d = s["acc"] - base
        print(f"{cond:<10} {s['acc']:>8.1f}% {d:>+12.1f}  {s['fmt']:>9.1f}% {s['out']:>8.0f}")
    print(f"\n(n={int(stats['neutral']['n'])} runs/condition · {model})")


if __name__ == "__main__":
    main()
