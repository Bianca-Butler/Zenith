# Zenith

**Project Status:** In Development

## Overview

Zenith is a trivia adventure in which players climb a mountain by thinking of uncommon answers to open-ended questions. Every accepted answer moves the player upward, with rarer answers rewarding greater elevation.

The objective is to reach the summit within a limited number of questions by balancing trivia knowledge and strategic thinking.

Zenith is currently playable as a Python command-line prototype, with a daily browser-based experience planned for a future release.

## Gameplay

Players embark on an expedition to reach the summit of a 2,500-meter mountain by answering a series of trivia questions.

- Each expedition consists of a maximum of 10 questions.
- Players can submit one accepted answer per question.
- Unrecognized or blank answers allow additional attempts.
- Players can skip questions without losing elevation.
- Elevation gained is determined by the rarity of the accepted answer.
- Rarer answers award greater elevation.
- Answer rarity and elevation rewards are displayed immediately.
- Players do not lose previously gained elevation.
- The expedition ends when the player reaches the summit or completes all available expedition questions.

### Rarity System

Each accepted answer belongs to one of five rarity classifications.

| Rarity | Elevation Reward |
| --- | ---: |
| Common | 100 m |
| Uncommon | 200 m |
| Rare | 300 m |
| Epic | 400 m |
| Legendary | 500 m |

Elevation rewards are capped at the mountain's summit.

## Features

### Implemented

- Functional command-line prototype
- Open-ended trivia questions
- 10 questions with 143 accepted answers
- Five-tier rarity classification system
- Rarity-based elevation rewards
- Answer validation and input normalization
- Question skipping and retry functionality
- Immediate answer rarity feedback
- Summit detection and expedition completion
- Individual question response time tracking
- Expedition results and performance statistics
- Answer history tracking
- Replay functionality
- JSON-based question management and validation
- Automated unit and integration testing

### Planned

- Browser-based gameplay
- Daily Expedition game mode
- 30-second question countdown timer
- Automatic handling of unanswered questions
- Interactive mountain progression visualization
- Post-expedition answer review
- Expanded trivia question bank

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
- unittest.mock

### Development Tools

- Visual Studio Code
- Git
- GitHub

## Getting Started

The current command-line prototype uses Python's standard library and does not require additional dependencies.

### Prerequisites

- Python 3.12 or higher (recommended)
- Git (if cloning the repository)

### Installation

Clone the repository.

```bash
git clone https://github.com/Bianca-Butler/Zenith.git
```

Navigate to the project directory.

```bash
cd Zenith
```

### Running the Game

From the project's root directory, run the following command.

```bash
python -m src.main
```

### Controls

| Input | Action |
| --- | --- |
| Text response | Submit an answer |
| `skip` | Skip the current question |
| `yes` or `y` | Start another expedition |
| `no` or `n` | Exit the game when prompted |
| Enter | Confirm input |

## Testing

Zenith currently includes 92 automated tests covering individual components, gameplay mechanics, data validation, exception handling, and integration between core systems.

### Test Suite

| Component | Tests |
| --- | ---: |
| Question | 8 |
| Player | 5 |
| QuestionBank | 8 |
| Game | 14 |
| GameResults | 13 |
| Game Integration | 9 |
| Data Loader | 19 |
| Core Integration | 12 |
| Main Application | 4 |
| **Total** | **92** |

### Running Tests

Run the complete automated test suite from the project's root directory.

```bash
python -m unittest discover -s tests -v
```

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
│   ├── test_core_integration.py
│   ├── test_data_loader.py
│   ├── test_game.py
│   ├── test_game_integration.py
│   ├── test_game_results.py
│   ├── test_main.py
│   ├── test_player.py
│   ├── test_question.py
│   └── test_question_bank.py
├── .gitignore
└── README.md
```

| Directory | Description |
| --- | --- |
| `data/` | Stores trivia questions, accepted answers, and rarity classifications. |
| `src/` | Contains the core gameplay logic, data loading, configuration, and command-line interface. |
| `tests/` | Contains automated unit, integration, and application-level tests. |

## Development Roadmap

- [x] Phase 1 - Project Planning
- [x] Phase 2 - Technical Planning
- [x] Phase 3 - Project Setup and Initialization
- [x] Phase 4 - Core Game Development
- [ ] Phase 5 - Web Application Development
- [ ] User Interface Design
- [ ] Testing and Refinement
- [ ] Deployment

## Project Status

Zenith has completed its core game development stage.

A functional command-line prototype has been developed in Python, featuring rarity-based elevation rewards, answer validation, expedition statistics, response time tracking, JSON-based question management, and replay functionality.

The core gameplay system has been tested through 92 automated tests and manual gameplay testing.

Development will continue with the transition to a browser-based implementation using Flask, HTML, CSS, and JavaScript.

This repository will be updated throughout the development process.