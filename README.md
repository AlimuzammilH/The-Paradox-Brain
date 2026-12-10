# The Paradox Brain

*A quiet engine for hard thoughts.*

> **v0.22.1.** A working research tool, published as it stands. On the seven-question test it beats a plain chatbot clearly and comes out ahead of [Hegelion](https://github.com/Hmbown/Hegelion) on the same model (3 wins, 1 loss, 3 ties). That is seven questions and one judge, not a final verdict; the full 30-question run with two judges comes next. The numbers, including where it still falls short, are in [the benchmark](#the-benchmark).

![The Paradox Brain thinking through a contradiction](docs/brain.webp)

The Paradox Brain works through opposing arguments. It finds the point where they actually clash and builds a resolution that goes past compromise. A language model left to itself settles every conflict the same way ("both sides have a point, balance is key"), and Paradox is built so that answer scores zero.

It has two modes. Blue mode answers hard questions: dilemmas, paradoxes, arguments you want taken apart. Red mode settles contradictions between sources: give it two claims, or two whole reports as PDF or Word files, and it tells you whether they genuinely contradict each other, hold under different conditions, or don't say enough to decide.

It runs on your own machine, with whatever language model you choose. It also works as an MCP server, so Claude Desktop, Cursor or VS Code can call it as a tool.

**What it connects to:** only the language model you set in `.env`, and Wikipedia, to check the facts in the finished answer. Nothing else: no analytics, no outside server of ours, no second model behind the scenes.

## How it works

Two models do two separate jobs.

The language model writes. It can be anything behind an OpenAI-compatible endpoint: Ollama, LM Studio, llama.cpp, vLLM or a cloud API. The default is `qwen2.5:7b-instruct` on Ollama; the benchmark below ran on Qwen 3.8 27B through Groq.

The NLI model judges. It is a DeBERTa-large cross-encoder trained on adversarial inference data, and it answers one question about a pair of sentences: does the second contradict the first, follow from it, or say nothing about it? It has no opinions to talk it into, so the writer never grades its own work. Smaller NLI models were tried and dropped, because they flag any sentence that mentions both sides as a contradiction, which makes them useless for judging a synthesis.

### One answer

1. Draft: the language model answers the question plainly. This is raw material, not the answer.
2. Map: the disagreement gets pinned down: both positions, the short claims each rests on, and the crux they turn on. The NLI model scores the claims against each other to find the core clash.
3. The movement: the draft's position is criticised on its own terms (what it leads to, where it contradicts itself), and the strongest opposite position is built from that failure. Then both are taken apart together: what each gets right, why each fails, and a position that keeps what is true in both and goes somewhere neither started from, or says plainly that one side is simply right. Code checks every step before the next one runs: the new position may not quietly restate one of the sides (judged by meaning with the NLI model, not by wording), may not blend them into "balance", and has to survive its strongest objection. A step that fails gets sent back.
4. Write: the model writes one answer from that checked reasoning, in its own words: the verdict first, what it turns on, each side at full strength, the resolution, one concrete case, and the price: what the verdict costs and who pays.
5. Fact check: the answer's own factual claims (events, dates, people, laws, studies) are looked up on Wikipedia. A sentence the evidence clearly contradicts is corrected or dropped; nothing else in the answer changes. With no internet it is skipped and the answer stands as written.

If a step keeps failing its checks, Paradox falls back to its earlier, simpler form of answer rather than handing over something broken.

The shape of the answer follows the kind of question:

| Kind | What a strong answer does |
|---|---|
| Hidden premise | names the assumption that fails, early, shows why it seemed true and what replaces it |
| Surprising truth | says plainly that the strange conclusion is right, then shows why it only looks absurd |
| Broken concept | shows which concept breaks under the strain and what repair works |
| Two meanings | splits the word into its meanings first, then settles the real question left over |
| Trade-off | gives the rule for where the line goes, the price paid at that line and who pays it |
| Facts | says what the evidence shows, how big the effect is, and when it flips |

### Red mode

Two claims go straight to the resolver. Two reports go through the report layer first, which reads PDF and Word files, picks out each report's findings, and pairs findings that talk about the same thing using the embedding and NLI models. No language model is involved in reading or pairing. Each clash it finds then goes to the resolver, which decides between three outcomes: a genuine contradiction (the two measure the same thing the same way and still disagree), different conditions (they measure different things, such as a median against a 99th percentile, or one year against five), or not enough information to tell. The reports' overall verdict follows from their clashes by rule.

### In conversation

A new claim, question, dilemma or paradox runs the full dialectic. If you push back, your objection becomes the antithesis and the last synthesis becomes the thesis, so you take the opponent's seat. Asking "why?" gets a walk through its own reasoning; it does not explain itself unless asked. Ratings from 1 to 5 are stored with each answer.

### Memory

Every resolved tension is stored with its embedding in one SQLite file in the `data` folder next to the launchers. When a related question comes up, related conclusions come back with it. It learns slowly and forgets rarely: it only drops conclusions you rated badly, or ones that went unused for six months and scored poorly.

## Using it

You bring the language model: a free local one through Ollama, or your own API key for a hosted one (Groq, Google Gemini, OpenAI, anything OpenAI-compatible). Copy `.env.example` to `.env`, remove the `# ` from the three lines of one block, and put in your key. With no block switched on, Paradox uses Ollama with `qwen2.5:7b-instruct`.

Then start it:

| | Conversation in the terminal | The brain in your browser |
|---|---|---|
| Windows | double-click `Start Paradox.bat` | double-click `Start Paradox Brain.bat` |
| Mac (Apple Silicon or Intel) | double-click `Start Paradox.command` | double-click `Start Paradox Brain.command` |
| Linux (x86-64) | `./start.sh` | `./start.sh --brain` |

The first run sets up a private copy of Python 3.12 and the libraries Paradox needs, all inside this folder; deleting the folder removes everything. It only installs Ollama and downloads a local model if your `.env` points at Ollama (or you have no `.env`); with an API key set, nothing large is downloaded except the two judging models (about 1 GB). On Mac and Linux, install [Ollama](https://ollama.com/download) yourself first if you want a local model.

On a Mac, the first time you open a `.command` file macOS may say it is from an unidentified developer: right-click it, choose Open, then Open again. After that a double-click works.

```
you  Freedom requires individualism. Freedom requires collective action.
  · core clash ...          (with --trace, each phase shows as it happens)
paradox  ...
you  /why
you  4                      (rate the answer 1-5)
```

Commands: `/why` explains the last answer, `/trace` shows the raw reasoning with no model in between, `/rate N [note]` or a single digit rates it, and `/quit` exits.

Any OpenAI-compatible endpoint works: Ollama, LM Studio, llama.cpp's server, vLLM, OpenAI, Groq, Gemini. `.env.example` has ready blocks for the common ones; the settings are:

```
PARADOX_LLM_URL=http://localhost:11434/v1
PARADOX_LLM_MODEL=llama3.1:8b
PARADOX_LLM_KEY=ollama
PARADOX_MAX_DEPTH=2          # dialectic rounds
PARADOX_PATTERNS=2           # moves tried per round
```

### MCP mode

Paradox can run as an MCP server, so the assistant you already use can call it when a question needs it. Double-click `Paradox MCP setup.bat` (Windows) or `Paradox MCP setup.command` (Mac), or run `./start.sh --mcp-setup` (Linux). It sets things up if needed, fetches the judging model once, and prints the exact config to paste into Claude Desktop, Cursor or VS Code (also saved as `mcp-config.json`). Restart the client and three tools appear:

| Tool | What it does |
|---|---|
| `paradox_answer` | a hard question in, Paradox's answer out |
| `paradox_resolve` | two or more claims in: different conditions, genuine contradiction, or not enough information |
| `paradox_resolve_reports` | two report files on your computer (PDF, Word, .txt, .md) in: every clash between them, resolved |
| `paradox_result` | a job id in: the result once the thinking is done |

Paradox still thinks with the model set in `.env`, your own key or your own local model, and hands the finished answer back to the assistant. A full answer takes several minutes, longer than assistants wait for one tool call, so each tool comes back within about 45 seconds: with the result if it's ready, otherwise with a job id, and the assistant calls `paradox_result` until the answer is in. It reports each phase as it goes.

### The brain

Start it with the brain launcher above and it opens http://localhost:8100. You start outside a brain floating in a dark nebula. When you ask something, the camera dives inside and every phase of the thinking plays out where it happens: claims form as stars in the left and right hemispheres, contradictions arc between them, the ring of moves lights up, candidates cross the corpus callosum, and the winning synthesis collapses everything into a supernova before the answer assembles. Sound is off by default.

A switch in the corner flips between blue mode and red mode; in red mode you type two claims or drop in two report files.

The same API serves anyone who wants to build their own front end: `POST /api/chat` streams one event per thinking phase and then the reply, `POST /api/resolve` settles two claims, and `POST /api/resolve_reports` takes two files.

## The benchmark

Paradox is tested against the plain model: the same language model answering in one call as a thoughtful assistant. The question set is 20 prompts covering classic paradoxes, ethics, politics from several directions, economics, science, art and personal decisions.

A judge model (gpt-oss-120b) compares each pair of answers blind, twice, with the order swapped, and a system only wins a criterion if it wins in both orders. That cancels the judge's habit of preferring whichever answer it reads first, and it is why there are so many ties. The criteria are steelmanning both sides, finding the crux, getting past compromise, honesty about costs, consistency, economy of words, and insight (after reading it, do you understand why the problem arose and why it is settled).

### Where it stands

All runs below used Qwen 3.8 27B (through Groq) as the language model for every system, and gpt-oss-120b as the judge.

**Version 22, this release** (the seven-question test: freedom, the ship of Theseus, tolerance, security against privacy, tradition, ends and means, open against closed AI):

| Criterion | Paradox vs plain | | | Paradox vs Hegelion | | |
|---|---|---|---|---|---|---|
| | Paradox | Plain | Tie | Paradox | Hegelion | Tie |
| Overall | 3 | 0 | 4 | 3 | 1 | 3 |
| Beyond compromise | 6 | 0 | 1 | 0 | 0 | 7 |
| Crux | 4 | 1 | 2 | 4 | 1 | 2 |
| Honesty | 4 | 0 | 3 | 3 | 0 | 4 |
| Insight | 4 | 0 | 3 | 1 | 1 | 5 |
| Steelman | 3 | 1 | 3 | 3 | 1 | 3 |
| Economy | 0 | 5 | 2 | 4 | 0 | 3 |
| Consistency | 0 | 0 | 7 | 0 | 0 | 7 |

Against the plain model it gets past compromise on six of seven questions and never loses overall. Against Hegelion it wins three, loses one and ties three, and says it in fewer words (1,078 against 1,346 on average). Getting past compromise is level between the two: neither beats the other on it. Versions 23 and 24 tried to push further on that and scored worse, so this release is version 22, with only the fact check added after the answer is written. Every answer and verdict: [`docs/results_v22.txt`](docs/results_v22.txt).

Earlier versions, on the full 20-question set:

**Against the plain model, version 12:**

| Criterion | Paradox wins | Plain wins | Tie |
|---|---|---|---|
| Overall | 8 | 4 | 8 |
| Beyond compromise | 12 | 0 | 8 |
| Crux | 9 | 2 | 9 |
| Honesty | 8 | 1 | 11 |
| Insight | 6 | 1 | 13 |
| Steelman | 5 | 8 | 7 |
| Economy | 0 | 4 | 16 |
| Consistency | 0 | 0 | 20 |

**Against Hegelion, version 12:**

| Criterion | Paradox wins | Hegelion wins | Tie |
|---|---|---|---|
| Overall | 7 | 8 | 5 |
| Crux | 10 | 4 | 6 |
| Honesty | 8 | 3 | 9 |
| Economy | 18 | 0 | 2 |
| Steelman | 6 | 6 | 8 |
| Insight | 4 | 10 | 6 |
| Beyond compromise | 0 | 14 | 6 |
| Consistency | 0 | 1 | 19 |

Version 12 led the plain model clearly but lost to Hegelion on getting past compromise (0 to 14) and on insight. Closing that gap is what versions 13 to 22 were for. Full outputs: [`docs/results_v12.txt`](docs/results_v12.txt), [`docs/results_v13.txt`](docs/results_v13.txt).

Red mode was tested on 15 pairs of conflicting claims with a known right outcome, and on 3 pairs of generated PDF reports.

| | Paradox | Plain |
|---|---|---|
| All 15 claim pairs | 13 | 10 |
| Different conditions (8) | 8 | 6 |
| Genuine contradiction (4) | 2 | 4 |
| Not enough information (3) | 3 | 0 |
| PDF report pairs (3) | 3 | not tested |

The plain model calls nearly everything a contradiction, which is why it gets all the real contradictions and none of the cases where there is too little to decide. Paradox is right more often, and genuine contradictions are where it still misses.

[Hegelion](https://github.com/Hmbown/Hegelion) runs its own thesis, antithesis and synthesis prompts in three calls on the same model.

The red-mode numbers above are from version 12. Later versions changed how the resolver treats two claims about the same data source, and added five held-out cases (20 now); those are scored in the next full run.

## Hardware

| | |
|---|---|
| GPU | 6 GB of VRAM runs a 7B model (GTX 1660 Ti) |
| CPU | runs the NLI and embedding models and leaves the GPU to the language model |
| RAM | 16 GB |
| Disk | about 6 GB: 4.7 GB for the language model, about 1 GB for the judging models |

One answer takes about ten model calls, a few more when a check sends a step back. In the benchmark on Groq's free tier that came to about ten minutes an answer, against under a minute for the plain model and about six for Hegelion, and much of that was waiting on rate limits. It is a tool for hard thoughts, not quick ones.

## Why it exists

- Most debate is performance. This is dissection.
- Language models are either too large or too simple. This balances.
- I wanted something that doesn't flatter, only processes.

## Limitations

- Struggles with humour
- Doesn't handle raw emotion well
- Will not pretend to care
- It knows only what the language model under it knows. The structure keeps it honest, not omniscient. The fact check catches false claims Wikipedia clearly contradicts, nothing more.
- English only for now. The checks (the NLI model, the phrase checks, English Wikipedia) are built for English.
- In MCP mode the assistant has to keep asking for the result while Paradox thinks. Claude does this on its own; if another assistant stops after the first reply, ask it to call `paradox_result` with the job id.

## What's next

- The full 30-question run, with a second judge model, so the results don't rest on seven questions and one judge's taste.
- Facts before reasoning: looking things up before the thinking starts, and up-to-date web search for recent events.
- More languages: Chinese, Japanese, German, Spanish, French, Hindi and Arabic, with checks that work in each.

## What's in this repository

Paradox's own code ships compiled: the files in `bin/` are machine code built from the source for each system, not Python you can read. The launchers, the brain's interface and the settings file are plain. The full source and the benchmark harness stay private.

## Licence

The Paradox Brain is released under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). You can run it and share it for noncommercial purposes: personal study, research and testing, hobby projects, and use by charities, schools, universities, public research bodies and government institutions. Using it in a commercial product or service, or inside a company for commercial work, needs a separate commercial licence. For that, open an issue titled "Commercial licence" on this repository.

## Contact

Not provided. If you understand the tool, you'll know how to improve it. If you don't, no explanation will suffice.
