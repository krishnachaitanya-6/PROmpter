# PROmpter

Turn a rough, plain-language request into a structured prompt you can paste into any AI tool.

You describe what you want in ordinary words. PROmpter classifies the request, picks a proven prompt structure for that kind of task, and rewrites your request into role, objective, requirements, constraints and expected output. It runs on a small model through [Ollama](https://ollama.com) on your own machine: no API key, no account, and nothing you type leaves your computer.

## About this fork

This repository is a fork of [krishnachaitanya-6/PROmpter](https://github.com/krishnachaitanya-6/PROmpter), the original project by [Krishna Chaitanya](https://www.linkedin.com/in/tumbali-krishna-chaitanya-1953b5342). It is maintained as a fork by [Tarun450](https://github.com/Tarun450).

**License:** no `LICENSE` file has been added yet, by this fork or upstream. The code is the original author's work. Please check with the original author before reusing or redistributing it.

## How it works

```
index.html ──POST /generate──▶ main.py ──▶ pipeline.generate(text)
                                                │
                        ┌───────────────────────┼───────────────────────┐
                        ▼                       ▼                       ▼
                   analyzer                architect              generator
              (classify + extract)    (pick prompt structure)  (write the prompt)
                        │                       │                       │
                        └───────────▶ ollama_client ◀───────────────────┘
                                      (the one Ollama seam)
                                                │
                                     evaluator + history
```

1. **Analyzer** — the local model sorts your text into one of eight categories (Image Generation, Web Development, Software Development, AI Agent Development, Data Analysis, Content Writing, Research, Other) and extracts the objective, requirements, constraints and anything missing.
2. **Architect** — picks the prompt structure for that category. Five categories have dedicated structures; the rest use a sensible default (role, objective, requirements, constraints, expected output).
3. **Generator** — the model rewrites your request into that structure. It is instructed not to invent requirements: missing details are marked, not made up.
4. **Evaluator** — a simple check that the prompt actually contains an objective, requirements, constraints and an expected output, reported as a percentage.
5. **History** — every request and result is appended to `prompts_history.json` next to `history.py`, on your machine only.

All model calls go through one module, `ollama_client.py`, which holds the server address, model name, timeouts and reply parsing. Change the model in one place and both steps follow.

## Project structure

```
PROmpter/
├── index.html          # the whole website: page, styles and script in one file
├── assets/moments/     # vendored counter-roll animation for the stats band
├── main.py             # FastAPI app: GET / and POST /generate
├── pipeline.py         # the five-step pipeline behind one generate(text) call
├── ollama_client.py    # the single seam to the local Ollama server
├── architect.py        # category → prompt structure templates
├── evaluator.py        # four keyword checks on the generated prompt
├── history.py          # appends to prompts_history.json
├── prompts_history.json
└── requirements.txt
```

## Prerequisites

- **Python 3.10 or newer**
- **Ollama**, with the model pulled once:

  ```bash
  ollama pull qwen2.5:3b
  ```

## Run it

```bash
git clone https://github.com/Tarun450/PROmpter.git
cd PROmpter
python -m pip install -r requirements.txt
```

Start Ollama if it is not already running (`ollama serve`), then in a second terminal start the backend **on port 8001** (the page expects it there):

```bash
uvicorn main:app --port 8001
```

Serve the page over HTTP so its script modules load — opening the file directly also works, but the animated figures need HTTP:

```bash
python -m http.server 5500
```

Then open <http://localhost:5500> and describe what you want.

## API

### `GET /`

```json
{ "message": "PROmpter API is running" }
```

### `POST /generate`

Request:

```json
{ "text": "Create a modern portfolio website for a third-year CSE student using HTML, CSS and JavaScript." }
```

Response:

```json
{
  "success": true,
  "category": "Web Development",
  "analysis": {
    "category": "Web Development",
    "objective": "Create a modern portfolio website for a third-year CSE student",
    "requirements": ["HTML", "CSS", "JavaScript"],
    "constraints": [],
    "missing_information": []
  },
  "generated_prompt": "ROLE …\nOBJECTIVE …\n…",
  "evaluation": {
    "score": 100,
    "checks": {
      "has_objective": true,
      "has_requirements": true,
      "has_output": true,
      "has_constraints": true
    }
  }
}
```

Errors: `400` for empty input; `502` when the local model cannot be reached (Ollama not running, or the model not pulled).

## Configuration

Set environment variables before starting the backend if your setup differs from the defaults:

| Variable | Default | Meaning |
|---|---|---|
| `OLLAMA_URL` | `http://localhost:11434/api/chat` | Ollama chat endpoint |
| `PROMPTER_MODEL` | `qwen2.5:3b` | Model used for both steps |

A larger model (for example `qwen2.5:7b`) gives noticeably better prompts, at the cost of slower replies on modest hardware.

## Notes and limitations

- **Local means local.** Requests go to Ollama on your machine and nowhere else. There is no authentication because there is no server to protect.
- **The evaluator is a sanity check, not a judge.** It only confirms the prompt contains the expected sections (objective, requirements, output, constraints). Quality still depends on the model.
- **History is a plain JSON file** (`prompts_history.json`) in the project folder. Clear it by deleting or emptying the file.
- **Output quality varies** with the request and the model. The generator uses marked gaps instead of invented details, but always read the prompt before sending it somewhere that matters.

## Keeping this fork in sync with upstream

```bash
git remote add upstream https://github.com/krishnachaitanya-6/PROmpter.git  # once
git fetch upstream
git merge upstream/main
```

## Credits

- Original project and author: [Krishna Chaitanya](https://github.com/krishnachaitanya-6/PROmpter)
- This fork: [Tarun450](https://github.com/Tarun450)
- The animated figures on the page use the `counter-rolls` moment from the design-taste-frontend kit, vendored under `assets/moments/`.
