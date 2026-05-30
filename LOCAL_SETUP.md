# Local model backend on the MSI (RTX 4070) — beginner guide

Goal: run ChatterEcon's LLM agents on a model **on your own GPU** instead of the cloud, so you can
do bulk runs (k-run variance, λ-grids for M2/M3) with **no API key, no rate limits, no cost**.

**Mental model:** one program — **Ollama** — runs a model on your RTX 4070 and exposes it on a local
web address (`http://localhost:11434`). It speaks the same "OpenAI" protocol our cloud client
already uses, so our code talks to it the same way. Everything below runs **inside WSL2 (Ubuntu)**,
your Linux box on Windows. The only thing on the Windows side is the GPU driver.

> Your hardware: i7-13700HX / 64 GB RAM / **RTX 4070 Laptop = 8 GB VRAM**. That 8 GB is the real
> constraint — it comfortably fits a **7–8B model** (our default). Bigger models spill to the CPU
> and get slow; see the size table at the end.

Two kinds of terminal appear below — watch the label:
- 🪟 **PowerShell** = the blue Windows terminal (search "PowerShell" in Start).
- 🐧 **WSL/Ubuntu** = your Linux shell (search "Ubuntu" in Start, or run `wsl` in PowerShell).

---

## Step 1 — Windows: install/update the NVIDIA driver

The GPU is shared into WSL2 by the **Windows** NVIDIA driver. You do *not* install CUDA inside Linux.

1. Install the latest **NVIDIA driver** for your laptop GPU — easiest via the **NVIDIA app**
   (download from nvidia.com/app), open it → *Drivers* → *Update*. Or GeForce Experience.
2. Reboot if it asks.

That's the only Windows-side step.

## Step 2 — Windows: make sure WSL2 is current

In 🪟 **PowerShell**:

```powershell
wsl --version        # should print "WSL version: 2.x..."; if the command is unknown, run the next line
wsl --update
wsl --shutdown       # restart WSL so the fresh GPU driver is picked up
```

If you don't have Ubuntu yet: `wsl --install -d Ubuntu`, then set a username/password when it opens.

## Step 3 — WSL: confirm the GPU is visible (important gate)

Open 🐧 **Ubuntu** and run:

```bash
nvidia-smi
```

✅ You should see a table listing **NVIDIA GeForce RTX 4070** and a memory figure (~8192 MiB).
❌ If you get `command not found` or "No devices were found": your Windows driver is too old or WSL
didn't restart. Redo Step 1, then `wsl --shutdown` in PowerShell, reopen Ubuntu, try again.

Don't continue until `nvidia-smi` shows the 4070.

## Step 4 — WSL: install Ollama

In 🐧 **Ubuntu**:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

The installer detects the NVIDIA GPU and sets up a background service. Verify it's running:

```bash
ollama --version
ollama list          # empty list is fine — it means the service answered
```

If `ollama list` errors with "could not connect", start the server manually in its own tab and leave
it running:

```bash
ollama serve
```

## Step 5 — WSL: download the model

```bash
ollama pull qwen2.5:7b-instruct
```

This downloads ~4.7 GB once (it's cached after). `qwen2.5:7b-instruct` is a strong 7B that follows
our JSON reply format well and fits 8 GB VRAM. (Alternatives in the table below.)

Quick test that it answers and obeys JSON:

```bash
ollama run qwen2.5:7b-instruct 'Reply ONLY with JSON: {"ok": true}'
```

## Step 6 — WSL: confirm it's running on the GPU (not the CPU)

While a generation is happening (or right after), run:

```bash
ollama ps
```

Look at the **PROCESSOR** column: you want **`100% GPU`**. If it says something like `48%/52% CPU/GPU`,
the model didn't fully fit and spilled to CPU (it'll be slow) — pick a smaller model from the table.
You can also watch VRAM fill up with `nvidia-smi` (an `ollama` process using ~5–6 GB).

## Step 7 — WSL: get the project + `uv`

Install `uv` (the Python runner this repo uses):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc            # or just open a new Ubuntu tab so `uv` is on PATH
```

Clone the repo (it's private — Git will ask you to log in to GitHub; use your account / a token):

```bash
git clone https://github.com/Nasferatuss/multi-pulti.git
cd multi-pulti/chatterecon
```

(If you already cloned it before, just `cd` in and `git pull`.)

## Step 8 — Run M2 on the local model 🎉

No key needed. The default backend address and model already match Ollama, so:

```bash
# sanity: a few rounds, main arm B2, no pauses (local has no rate limit)
uv run python run_m2.py --backend local --arm B2 --rounds 5 --sleep 0
```

The **first** round is slow (the model loads into VRAM); the rest are fast. You'll see per-round
welfare ratio / tokens / message length, then an aggregate line.

To run the experiment that tests our hypotheses — the three arms, many rounds — run each in turn:

```bash
uv run python run_m2.py --backend local --arm B0 --rounds 30 --sleep 0   # free language baseline
uv run python run_m2.py --backend local --arm B1 --rounds 30 --sleep 0   # penalty, no shared memory
uv run python run_m2.py --backend local --arm B2 --rounds 30 --sleep 0   # penalty + shared memory ★
```

Then compare the final `mean ratio` (quality) vs `mean tokens` (cost) across the three, and the
`say-len …→…` trend within B2 (does it shrink? → H1). That's the M2 science.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `nvidia-smi`: command not found / no devices | Update Windows NVIDIA driver (Step 1), then `wsl --shutdown` in PowerShell, reopen Ubuntu. |
| `ollama: command not found` | Open a new Ubuntu tab, or `source ~/.bashrc`. Re-run the install line if needed. |
| `could not connect to ollama` / connection refused on 11434 | The server isn't up. Run `ollama serve` in a spare tab (leave it open), or `sudo systemctl start ollama`. |
| `ollama ps` shows CPU %, generation is slow | Model spilled out of 8 GB VRAM → use a smaller model (table below) and `ollama pull` it, then `--backend local` picks it up via `LOCAL_MODEL`. |
| Want a different model | `ollama pull <name>`, then either edit `.env` (`LOCAL_MODEL=<name>`) or `export LOCAL_MODEL=<name>` before running. |
| First call times out | First load can take a minute on a cold model; just retry — it's cached after. The client already allows 300 s. |

## Choosing a model for 8 GB VRAM

| Model (`ollama pull …`) | Approx VRAM | Notes |
|---|---|---|
| **`qwen2.5:7b-instruct`** ← default | ~4.7 GB | Best balance; good at our JSON format. |
| `llama3.1:8b` | ~4.9 GB | Solid general alternative. |
| `qwen2.5:3b-instruct` | ~2.3 GB | Use if 7B is slow/spilling; weaker reasoning. |
| `qwen2.5:14b-instruct` | ~9 GB | ❌ Won't fully fit 8 GB → spills to CPU, slow. Avoid for now. |

Rule of thumb: stay at **7–8B**. The agents' prompts are tiny, so you don't need a big context window.

## How this fits the project

- **Cloud (GLM on the Mac)** — quick interactive/debug runs: `--backend glm` (needs `GLM_API_KEY`).
- **Local (Ollama on the MSI)** — bulk runs without rate limits: `--backend local`.
- Same code, same `.env`, swapped by one flag — both go through the OpenAI-compatible `LLMClient`
  seam in `chatterecon/llm.py`. Sync the two machines with plain `git pull` / `git push`.

This unblocks the k-run variance and λ-grid sweeps that the free GLM tier kept 429-ing.
