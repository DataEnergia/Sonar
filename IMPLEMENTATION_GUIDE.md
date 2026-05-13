# IMPLEMENTATION GUIDE — Step-by-step for OpenCode and Claude Code

> Read this **after** unpacking the `senti.zip` and **before** starting any agent.
> This guide tells you the exact sequence of actions and which agent does what.

---

## 0. Prerequisites checklist

Before doing anything else, make sure you have:

- [ ] Python 3.11 installed
- [ ] Ollama installed and running (`ollama serve` works)
- [ ] Node.js (for OpenCode if you use its TUI)
- [ ] Android Studio (latest stable)
- [ ] Android phone with 4GB+ RAM and USB debugging enabled
- [ ] Git installed
- [ ] A GitHub account with a fresh empty repo created (e.g., `github.com/yourusername/senti`)
- [ ] Disk space: ~30GB free (models, Android Studio, datasets)
- [ ] Network: stable enough to download Gemma 4 and whisper models (~5GB total)
- [ ] Claude Code installed (`npm install -g @anthropic-ai/claude-code` or your method)
- [ ] OpenCode installed (`npm install -g opencode-ai` or your method)
- [ ] Anthropic API key configured for Claude Code
- [ ] Provider API keys configured for OpenCode (whichever you'll use: OpenAI for GPT, etc.)

---

## 1. Unpack and initialize the repository

```bash
# 1.1 Unpack
unzip senti.zip
cd senti

# 1.2 Initialize git
git init
git add .
git commit -m "chore: initial scaffold for Senti hackathon submission"

# 1.3 Link to GitHub
git remote add origin git@github.com:yourusername/senti.git
git branch -M main
git push -u origin main

# 1.4 Create worktrees for parallel work
#     Each track works in its own branch + filesystem location
mkdir -p ../senti_worktrees

git worktree add ../senti_worktrees/track_a -b track_a
git worktree add ../senti_worktrees/track_b -b track_b
git worktree add ../senti_worktrees/track_c -b track_c
git worktree add ../senti_worktrees/track_d -b track_d

# Now each worktree is a fully-functional copy of the repo on a different branch.
# Agents in different worktrees do not collide on file edits.
```

After this you have:

```
~/your/path/
├── senti/                              # main branch (orchestrator)
└── senti_worktrees/
    ├── track_a/                        # branch track_a
    ├── track_b/                        # branch track_b
    ├── track_c/                        # branch track_c
    └── track_d/                        # branch track_d
```

---

## 2. Recommended agent assignment

Based on the task profiles:

| Track | Recommended agent | Why |
|---|---|---|
| **Track A** (Desktop Python) | **Claude Code (Sonnet)** | Architectural complexity, long context, needs to integrate multiple modules. Sonnet is strong here. |
| **Track B** (Android Kotlin) | **OpenCode with GPT-5 Codex or DeepSeek** | Long file generation, mechanical Kotlin scaffolding, can iterate on Android Studio errors quickly. |
| **Track C** (Dataset generation) | **OpenCode with Kimi** or **Claude Code (Haiku)** | Creative writing of scenarios + scripted TTS pipeline. Lower-stakes track. |
| **Track D** (Evaluation) | **Claude Code (Sonnet)** | Analytical reasoning, iterative thinking, careful interpretation of metrics. |

You can also do all four with Claude Code if budget allows — it just costs more API tokens. The above is the cost/quality balance recommendation.

---

## 3. Start the Spike (24h validation)

**Do this first**, in the **main worktree** (or wherever you have your dev environment set up).

### 3.1 Run spike interactively (you, not the agents)

Open `docs/SPIKE_PLAN.md`. Execute spikes 1-5 in order. For each:

- Use **Claude Code in the main repo directory** to help you write the spike code if needed
- Run it
- Document the result in `track_d_eval/reports/spike_report.md` (create this file)

The spike report template is at the bottom of `docs/SPIKE_PLAN.md`.

**Decision point at end of spike (hour ~7):**

- All 5 PASS → proceed to full development
- 1-2 PARTIAL → proceed with documented mitigations
- 3+ FAIL → consider pivoting Android to PWA (see SPIKE_PLAN bailout)

Do not start the parallel tracks until the spike is done. This single rule saves you from sinking 30 hours into a dead end.

---

## 4. Launch the parallel agents (after spike PASS)

### 4.1 Launch Track A — Claude Code

```bash
cd ../senti_worktrees/track_a
claude code
```

Inside Claude Code, when it opens:

**Step 1: Send the system prompt.**

Open `agents/TRACK_A_DESKTOP.md`, copy the section marked "System prompt (paste this as your initial system message)", paste it as your first message to Claude Code.

(In Claude Code, you can use a slash command or just paste it as the first message — Claude Code will treat the early message as session context.)

**Step 2: Send the kickoff prompt.**

Wait for Claude Code to acknowledge. Then send the "Kickoff prompt" from the same file.

**Step 3: Let it run.**

Claude Code will:
- Read all referenced files
- Confirm understanding (listing enums, contracts, rules)
- Begin Task 0 (environment setup)
- Continue through Tasks 1-7 with PROGRESS.md updates

You monitor by:
- Checking `track_a_desktop/PROGRESS.md` every couple hours
- Reviewing commits in branch `track_a`
- Stepping in if it asks a clarifying question

### 4.2 Launch Track B — OpenCode

In a new terminal:

```bash
cd ../senti_worktrees/track_b
opencode
```

In OpenCode TUI:

- Press `/` to access commands, select model (GPT-5 Codex or DeepSeek-Coder)
- Paste the system prompt from `agents/TRACK_B_ANDROID.md`
- Then paste the kickoff prompt
- Let it run

OpenCode supports persistent sessions; you can come back and resume.

### 4.3 Launch Track C — OpenCode (or Claude Code Haiku)

```bash
cd ../senti_worktrees/track_c
opencode  # or: claude code --model claude-haiku-4-5
```

Same protocol: system prompt → kickoff prompt → let it run.

### 4.4 Launch Track D — Claude Code

```bash
cd ../senti_worktrees/track_d
claude code
```

Important: Track D depends on Track A and Track C being at minimum-viable state. The Track D agent's kickoff prompt explicitly handles this — if A/C aren't ready, it works on Task 0 (analysis tooling skeleton) while waiting.

---

## 5. Orchestration (your role)

You are the **orchestrator**. The agents do the implementation. Your job:

### 5.1 Daily routine (every ~3 hours)

1. **Check each track's `PROGRESS.md`**
2. **Read `docs/BLOCKERS.md`** — resolve cross-track blockers
3. **Read `docs/CLARIFICATIONS_NEEDED.md`** — answer contract questions
4. **Review recent commits** — sanity check no track is going off-spec
5. **Merge milestones to main** when a track reaches a stable checkpoint:
   ```bash
   cd /path/to/senti     # main worktree
   git checkout main
   git merge track_a     # or whichever finished a milestone
   git push
   ```

### 5.2 Cross-track integration moments

Plan these explicitly:

- **Hour 24:** Track C delivers initial 10 audios → Track A validates pipeline against them
- **Hour 48:** Track C delivers full 75 audios → Track D runs first evaluation
- **Hour 60:** Track D delivers first iteration report → if F1 low, you decide whether to continue iterating or freeze prompt early
- **Hour 96:** Track B delivers APK running on physical phone → start video recording
- **Hour 120:** All tracks deliver final → write-up and final submission

### 5.3 When an agent gets stuck

Common stuck patterns and how to unblock:

| Symptom | Likely cause | Action |
|---|---|---|
| Agent keeps asking clarifying questions | Spec is genuinely ambiguous | Update the relevant `docs/` file, point agent to it |
| Agent commits non-sense code repeatedly | Wrong model for the task | Try a different agent (e.g., switch from GPT-5 to Sonnet) |
| Agent loops without progress | Lost context | Restart session, point it to PROGRESS.md to resume |
| Agent violates contracts | Did not read CONTRACTS.md | Stop, force it to re-read, revert offending commit |

### 5.4 Cost monitoring

Each track ~30-50 hours of agent time. Estimate:

- Claude Code Sonnet: ~$50-200 per track depending on file sizes
- OpenCode with GPT-5 Codex: ~$30-150 per track
- OpenCode with DeepSeek: ~$5-30 per track (cheap, but quality varies)

Set spending caps in each tool.

---

## 6. Day-by-day plan (mapped to agents)

### Day 1 (Tue) — Spike (24h)

- **You:** Run 5 spikes from `docs/SPIKE_PLAN.md`
- **Output:** `track_d_eval/reports/spike_report.md`
- **No agents launched yet** (or one Claude Code session in main to help write spike code)

### Day 2 (Wed) — Parallel development begins

- **Track A:** Environment, STT, classifier skeleton
- **Track B:** Project scaffold, manifest, audio service skeleton
- **Track C:** Scenario design (~30 of 75 scenarios written)
- **Track D:** Analysis tooling skeleton (waiting for A/C output)

### Day 3 (Thu) — Integration starts

- **Track A:** Pipeline, decision engine, first end-to-end run
- **Track B:** STT integration (whisper.cpp working), MediaPipe loading
- **Track C:** All 75 audios generated
- **Track D:** First baseline eval run

### Day 4 (Fri) — Polish and iteration

- **Track A:** Eval harness, optional live-mic mode, routing prototype
- **Track B:** Full UI, alerts, persistence, physical device tests
- **Track C:** Done; helps with adversarial set (stretch)
- **Track D:** Prompt iteration v2-v4

### Day 5 (Sat) — Demo and write-up

- **You + agents:** Record demo video
- **You:** Write Kaggle write-up
- **Track D:** Final holdout evaluation, final report
- **All tracks:** Final docs, LIMITATIONS.md, SBOM.md

### Day 6 (Sun) — Submission

- **You:** Last bugs, final review, submit by 18:00 BRT (margin against 20:59 BRT deadline)

---

## 7. Final submission checklist

The Kaggle submission requires:

- [ ] Public GitHub repo (push to `main`)
- [ ] Apache 2.0 LICENSE file (present)
- [ ] CC-BY 4.0 attribution in README (present)
- [ ] Working demo (APK file or hosted live)
- [ ] Demo video (3-5 minutes, YouTube unlisted or similar)
- [ ] Technical write-up (Kaggle notebook OR README on GitHub)
- [ ] Reproducibility instructions (`docs/SPEC.md` + per-track READMEs)
- [ ] Submission form filled on Kaggle competition page

---

## 8. Emergency fallback paths

If Track B (Android) is significantly delayed near deadline:

- **Submit Track A as the primary deliverable** (desktop Python with live-mic mode)
- Cite Track B as "in-progress" in write-up
- Lose LiteRT and Cactus prizes, retain Safety & Trust + Ollama prize alignment
- Still a strong submission

If overall progress is delayed:

- Reduce dataset to 25 audios (5 per scam category trim + 10 legitimate)
- Skip E4B routing (use E2B only)
- Skip adversarial set
- Ship what works

**Better to submit a smaller, honest, working system than an inflated promise.**

---

## 9. Communication discipline with agents

When you message an agent during a session, prefer:

- **Specific feedback:** "The CallReport JSON output is missing `model_versions` field per CONTRACTS.md section 1.5"
- **Pointer to source of truth:** "See `docs/EVAL.md` section 4.2"
- **One change at a time:** "Fix only the field validation. Don't refactor the module."

Avoid:

- Vague feedback: "make it better"
- Multiple changes at once: agents lose track
- Re-explaining what's already in `CONTRACTS.md` — point to the file instead

---

## 10. End

Once submitted, take a break. You earned it.

Whatever the outcome, you'll have:
- A working open-source elder-protection AI system
- Real production code in your portfolio
- Direct experience orchestrating multi-agent development
- A defensible technical artifact in a domain that matters

Good luck.
