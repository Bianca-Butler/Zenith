# Zenith

**Project Status:** In Development

## Overview

Zenith is a trivia adventure in which players climb a mountain by thinking of uncommon answers to open-ended questions. Every accepted answer moves the player upward, with rarer answers rewarding greater elevation.

The objective is to reach the summit within a limited number of questions by balancing trivia knowledge and strategic thinking.

Zenith is currently playable as a Python command-line prototype. A browser-based implementation is under development using Flask, HTML, CSS, and JavaScript, with a Daily Expedition game mode planned for a future release.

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

#### Core Gameplay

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

#### Web Application

- Flask application initialization and routing
- Homepage, gameplay, and results templates
- Dynamic HTML rendering using Jinja
- Browser-based expedition initialization
- Session-based expedition management
- UUID-based expedition identification
- Independent game instances across browser sessions
- Server-side game state management
- Dynamic question and elevation display
- Integration with the existing Python gameplay system
- Environment-based secret key configuration
- CSS and JavaScript file connections

#### Testing

- Automated unit testing
- Automated integration testing
- Flask route and template testing
- Session and game state management testing
- Independent expedition verification

### In Development

- Browser-based answer submission and validation
- Browser-based question skipping
- 30-second question countdown timer
- Automatic handling of unanswered questions
- Dynamic answer feedback and elevation progression
- Browser-based expedition results and replay
- User interface design and styling

### Planned

- Daily Expedition game mode
- Interactive mountain progression visualization
- Post-expedition answer review
- Expanded trivia question bank
- Public deployment

## Technology Stack

### Backend

- Python
- Flask

### Frontend

- HTML
- Jinja2
- CSS (stylesheet established; styling pending)
- JavaScript (script file established; functionality pending)

### Data Storage

- JSON
- In-memory expedition state storage

### Testing

- Python unittest
- unittest.mock
- Flask Test Client

### Development Tools

- Visual Studio Code
- Git
- GitHub
- Python Virtual Environments
- pip

## Getting Started

Zenith supports a functional command-line prototype and a browser-based application currently under development.

The command-line prototype uses Python's standard library. The web application and complete automated test suite require the additional dependencies listed in `requirements.txt`.

### Prerequisites

- Python 3.12 or higher (recommended)
- pip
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

### Running the Command-Line Prototype

From the project's root directory, run the following command.

```bash
python -m src.main
```

### Command-Line Controls

| Input | Action |
| --- | --- |
| Text response | Submit an answer |
| `skip` | Skip the current question |
| `yes` or `y` | Start another expedition |
| `no` or `n` | Exit the game when prompted |
| Enter | Confirm input |

### Setting Up the Web Application

Create a virtual environment.

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

Install the required dependencies.

```bash
python -m pip install -r requirements.txt
```

### Environment Configuration

The Flask application requires a secret key to sign session cookies.

Generate a temporary secret key for the current terminal session.

**Windows (PowerShell)**

```powershell
$env:ZENITH_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

**macOS/Linux**

```bash
export ZENITH_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

The secret key must be configured before starting the application. Keep the generated key private and exclude it from version control.

### Running the Web Application

Start the Flask development server.

```bash
python -m flask --app app run
```

Open the following address in a web browser.

```text
http://127.0.0.1:5000/
```

Select **Start Expedition** to initialize a new expedition and display the first trivia question.

The browser application currently supports expedition initialization, independent session management, and dynamic question rendering. Answer submission, countdown functionality, and expedition completion are still under development.

Active expeditions are stored in server memory and are cleared when the development server restarts.

Press `Ctrl + C` in the terminal to stop the development server.

## Testing

Zenith currently includes 159 automated tests covering individual components, gameplay mechanics, data validation, exception handling, template rendering, HTTP routing, session management, and integration between the web application and core gameplay systems.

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
| Flask Application | 8 |
| Gameplay Template | 17 |
| Results Template | 14 |
| Static Files | 2 |
| Game State Management | 6 |
| Gameplay Integration | 20 |
| **Total** | **159** |

### Running Tests

Install the required dependencies and activate the virtual environment before running the complete automated test suite from the project's root directory.

```bash
python -m unittest discover -s tests -v
```

### Latest Test Results

| Metric | Result |
| --- | ---: |
| Tests Executed | 159 |
| Tests Passed | 159 |
| Failures | 0 |
| Errors | 0 |
| Pass Rate | 100% |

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
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── game.js
├── templates/
│   ├── game.html
│   ├── index.html
│   └── results.html
├── tests/
│   ├── __init__.py
│   ├── test_app.py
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
├── app.py
├── README.md
└── requirements.txt
```

| File or Directory | Description |
| --- | --- |
| `data/` | Stores trivia questions, accepted answers, and rarity classifications. |
| `src/` | Contains the core gameplay logic, data loading, configuration, and command-line interface. |
| `static/` | Contains CSS stylesheets and JavaScript files. |
| `templates/` | Contains HTML templates rendered using Jinja. |
| `tests/` | Contains automated unit, integration, and application-level tests. |
| `app.py` | Manages Flask initialization, HTTP routing, browser sessions, and gameplay integration. |
| `requirements.txt` | Lists Python package dependencies and their versions. |

## Development Roadmap

- [x] Phase 1 - Project Planning
- [x] Phase 2 - Technical Planning
- [x] Phase 3 - Project Setup and Initialization
- [x] Phase 4 - Core Game Development
- [ ] Phase 5 - Web Application Development
    - [x] Flask Environment Setup
    - [x] Flask Application Initialization
    - [x] Webpage Structure and Templates
    - [x] Python Gameplay Integration
    - [x] Answer Submission and Validation
    - [ ] Countdown Timer and Time Management
    - [ ] Answer Feedback and Elevation Progression
    - [ ] Expedition Results
    - [ ] User Interface and Styling
    - [ ] Integration Testing and Phase Completion
- [ ] Testing and Refinement
- [ ] Deployment

## Project Status

Zenith has completed its core game development stage and is currently undergoing web application development.

A functional command-line prototype has been developed in Python, featuring rarity-based elevation rewards, answer validation, expedition statistics, response time tracking, JSON-based question management, and replay functionality.

The existing Python gameplay system has been integrated with Flask to support browser-based expedition initialization, independent player sessions, server-side game state management, and dynamic HTML rendering.

The project currently includes 159 passing automated tests alongside manual command-line and browser testing.

Development will continue with browser-based answer submission, validation, question progression, countdown functionality, expedition results, and user interface design.

This repository will be updated throughout the development process.