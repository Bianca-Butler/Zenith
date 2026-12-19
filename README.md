
# Zenith

**Project Status:** In Development

## Overview

A daily browser-based trivia adventure in which players climb a mountain by thinking of uncommon answers to open-ended questions. Every accepted answer moves the player upward, with rarer answers rewarding greater elevation. The challenge is to reach the top within a limited number of timed questions.

The project combines trivia, strategic thinking, and progression-based gameplay to create an engaging experience.

## Gameplay

Players embark on an expedition to reach the summit of a mountain by answering a series of trivia questions.

- Each expedition consists of a maximum of 10 questions.
- Players have 30 seconds to answer each question.
- Players can submit one valid answer per question.
- Only valid answers relevant to the question are accepted.
- Invalid or unrelated answers are rejected without counting as a submission.
- Elevation gained is determined by the rarity of the submitted answer.
- Rarer answers award greater elevation.
- If no valid answer is submitted before the timer expires, the question is marked as unanswered.
- Unanswered questions award no elevation.
- Players do not lose previously gained elevation.
- The expedition ends when the player reaches the summit or completes all available questions.

## Planned Features

- Daily Expedition game mode
- Open-ended trivia questions
- Rarity-based scoring system
- Elevation-based progression
- Question countdown timer
- Immediate answer rarity feedback
- Summit completion system
- Expedition results and performance statistics
- Post-expedition answer review

## Technology Stack

### Backend
- Python
- Flask (planned)

### Frontend
- HTML (planned)
- CSS (planned)
- JavaScript (planned)

### Data Storage
- JSON

### Testing
- Python unittest

### Development Tools
- Visual Studio Code
- Git
- GitHub

## Project Structure

```text
Zenith/
├── data/
│   └── questions.json
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── game.py
│   ├── game_results.py
│   ├── main.py
│   ├── player.py
│   ├── question.py
│   └── question_bank.py
├── tests/
│   ├── __init__.py
│   ├── test_data_loader.py
│   ├── test_game.py
│   ├── test_game_results.py
│   ├── test_player.py
│   ├── test_question.py
│   └── test_question_bank.py
├── .gitignore
└── README.md
```

| Directory | Description |
| --- | --- |
| `data/` | Stores trivia questions, answers, and rarity data. |
| `src/` | Contains the core application logic and Python modules. |
| `tests/` | Contains unit tests for individual application components. |

## Development Roadmap

- [x] Phase 1 - Project Planning
- [x] Phase 2 - Technical Planning
- [x] Phase 3 - Project Setup and Initialization
- [ ] Core Game Development(In Progress...)
- [ ] Command-Line Prototype
- [ ] Web Application Development
- [ ] User Interface Design
- [ ] Testing and Refinement
- [ ] Deployment

## Project Status

Zenith is currently in the core game development stage.

A functional command-line prototype has been completed in Python, featuring rarity-based elevation rewards, answer validation, question skipping, expedition results, and replay functionality.

Development will continue with expedition statistics, JSON-based question management, and integration testing before transitioning to a browser-based implementation.

This repository will be updated throughout the development process.