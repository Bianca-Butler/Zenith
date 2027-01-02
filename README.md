# Zenith

![A pixel-art climber overlooking snow-covered peaks at sunrise](static/images/home-banner.svg)

**In development · Phase 5 — Web Application and Gameplay Experience**

Zenith is a browser-based trivia adventure. Reach a **2,500-meter summit** in up to **10 questions** by finding uncommon answers to open-ended prompts.

For example, both *France* and *San Marino* answer “Name a country in Europe.” France earns 100 meters. San Marino earns 500. With 30 seconds on the clock, do you take the safe answer or keep thinking?

## How to play

1. Select **Start Expedition** to begin at 0 m.
2. Type an answer and select **Climb**. You can retry blank or unrecognized answers while the original countdown continues.
3. Watch the climber ascend as the game reveals your answer’s rarity and updates the elevation counter and ruler.
4. Review the feedback at your own pace. Select **Next Question** to start a fresh 30-second countdown.
5. Reach the summit or finish the tenth question, then select **View Results** to review your expedition.

Each question accepts one answer. Skipping or running out of time marks the question unanswered and awards zero meters. You never lose elevation.

### Rarity rewards

| Rarity | Elevation gained |
| --- | ---: |
| Common | 100 m |
| Uncommon | 200 m |
| Rare | 300 m |
| Epic | 400 m |
| Legendary | 500 m |

Elevation stops at 2,500 m. To reach the summit in ten questions, you need an average gain of 250 m per question.

## Features

- **Mountain ascent.** Layered SVG scenery scrolls at different speeds as you climb. A summit flag marks your destination.
- **Answer feedback.** Color-coded cards, particles and glow effects reveal rarity. Feedback remains visible until you continue. The game respects reduced-motion preferences.
- **Expedition results.** Review final elevation, the last question, answered and unanswered counts, average response time and the rarity breakdown. Animation and feedback review time are excluded from response statistics.
- **Session management.** Each browser session has its own expedition. Flask checks deadlines and rejects stale or duplicate submissions. Refreshing a question preserves its deadline.
- **Navigation.** Restart from the results page or return home. Leaving an unfinished expedition requires confirmation. Opening the dialog keeps the countdown running.

## Technology

| Area | Tools |
| --- | --- |
| Game logic and server | Python, Flask |
| Interface | Jinja2, HTML, CSS, vanilla JavaScript, SVG |
| Data | JSON question bank and in-memory expedition state |
| Automated testing | Python unittest, unittest.mock, Flask test client |

## Run locally

Python 3.12 or newer is recommended. You’ll also need pip and Git to follow the steps below.

```bash
git clone https://github.com/Bianca-Butler/Zenith.git
cd Zenith
python -m venv .venv
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ZENITH_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python -m flask --app app run
```

### macOS and Linux

If your system uses `python3`, use `python3 -m venv .venv` when creating the environment.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
export ZENITH_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app app run
```

Open [Zenith on localhost](http://127.0.0.1:5000/) and select **Start Expedition**. Press `Ctrl+C` in the terminal to stop Flask.

The temporary key signs Flask session cookies. Generate a key when starting in a new terminal and keep it out of version control. Restarting the server clears active expeditions held in memory.

### Command-line prototype

The original Python prototype uses the standard library. Run it from the project root.

```bash
python -m src.main
```


| Input | Action |
| --- | --- |
| Text response | Submit an answer |
| `skip` | Skip the current question |
| `yes` or `y` | Start another expedition |
| `no` or `n` | Exit the game when prompted |
| Enter | Confirm input |


## Testing

The latest local run passed **300 of 300 automated tests**. Coverage includes question loading, answer validation, scoring, timing, Flask routes, templates, session isolation, feedback transitions and expedition abandonment.

Run the suite from the project root with the virtual environment active and dependencies installed.

```bash
python -m unittest discover -s tests -v
```

Separate browser checks covered desktop, tablet and mobile layouts, reduced motion, summit progression and navigation. Manual playthroughs verified a five-answer summit climb and both exit dialog actions.

## Project structure

| Path | Purpose |
| --- | --- |
| [app.py](app.py) | Flask routes, sessions, timers and pending feedback |
| [src/](src/) | Game logic, player state, results, configuration and command-line entry point |
| [data/questions.json](data/questions.json) | Prompts and accepted answers grouped by rarity |
| [templates/](templates/) | Homepage, expedition and results templates |
| [static/css/](static/css/) | Shared and expedition styles |
| [static/js/game.js](static/js/game.js) | Countdown, ascent animations and gameplay interactions |
| [static/images/](static/images/) | Pixel-art climber, scenery and homepage banner |
| [tests/](tests/) | Unit and integration tests |
| [requirements.txt](requirements.txt) | Python dependencies |

## Development roadmap

- [x] Phase 1 — Game design
- [x] Phase 2 — Technical planning
- [x] Phase 3 — Project setup and initialization
- [x] Phase 4 — Core game development
- [ ] Phase 5 — Web application and gameplay experience
  - [x] Flask integration, timed questions and expedition results
  - [x] Homepage and gameplay interface
  - [x] Continuous ascent, rarity effects and persistent feedback
  - [x] Home navigation and exit confirmation
  - [ ] Results page styling and final visual refinements
  - [ ] Final integration review
- [ ] Phase 6 — Testing and refinement
- [ ] Phase 7 — Deployment

Future plans include a Daily Expedition mode, a larger question bank and post-expedition answer review.
