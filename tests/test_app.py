import os
import secrets
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from flask import render_template, session

from src.game import Game
from src.question_bank import QuestionBank
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, QUESTION_TIME_LIMIT, STARTING_ELEVATION

# Provide a temporary secret key for automated testing.
with patch.dict(os.environ, {
    "ZENITH_SECRET_KEY": secrets.token_hex(32)
}):
    from app import (
        app, activeGames, getActiveGame, questionBank,
        questionStartTimes, resetQuestionTimer, clearQuestionTimer,
        hasQuestionTimer, getElapsedTime, getRemainingTime, getResponseTime,
        gameFeedback, setGameFeedback, getGameFeedback, clearGameFeedback
    )


def advanceFeedback(client, gameID):
    return client.post("/next", data={
        "gameID": gameID,
        "questionNumber": getGameFeedback(gameID)["questionNumber"]
    })


class TestFlaskApplication(unittest.TestCase):

    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True
        self.addCleanup(setattr, app, "testing", self.originalTesting)
        self.client = app.test_client()

    def test_home_route_status_code(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_home_route_title(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn("<title>Zenith</title>", html)
        self.assertIn("<h1>Zenith</h1>", html)

    def test_home_route_description(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn(
            "Climb the mountain by answering trivia questions.",
            html
        )

    def test_home_route_instructions(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn("How to Play", html)
        self.assertIn("Answer up to 10 trivia questions.", html)
        self.assertIn(
            "You have 30 seconds to answer each question.",
            html
        )
        self.assertIn("Rarer answers earn more elevation.", html)
        self.assertIn("Unanswered questions earn no elevation.", html)
        self.assertIn(
            "Reach 2,500 meters to conquer the summit.",
            html
        )

    def test_home_route_start_button(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn("Start Expedition", html)

    def test_home_route_stylesheet(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn('href="/static/css/style.css"', html)

    def test_home_route_rejects_post(self):
        response = self.client.post("/")
        self.assertEqual(response.status_code, 405)

    def test_nonexistent_route(self):
        response = self.client.get("/nonexistent")
        self.assertEqual(response.status_code, 404)


class TestGameTemplate(unittest.TestCase):

    def setUp(self):
        self.context = {
            "questionNumber": 1,
            "maxQuestions": 10,
            "questionText": "Name a country in Europe.",
            "timeRemaining": 30,
            "elevation": 0,
            "mountainHeight": 2500,
            "message": None,
            "accepted": False,
            "answer": None,
            "rarity": None,
            "meters": 0
        }

    def renderGame(self):
        with app.test_request_context("/"):
            return render_template("game.html", **self.context)

    def test_game_template_title(self):
        html = self.renderGame()

        self.assertIn("<title>Zenith - Expedition</title>", html)

    def test_game_question_number(self):
        html = self.renderGame()

        self.assertIn("Question 1 of 10", html)

    def test_game_question_text(self):
        html = self.renderGame()

        self.assertIn("Name a country in Europe.", html)

    def test_game_dynamic_question_number(self):
        self.context["questionNumber"] = 7
        html = self.renderGame()

        self.assertIn("Question 7 of 10", html)

    def test_game_countdown_timer(self):
        html = self.renderGame()

        self.assertIn('<span id="timer">30</span>', html)

    def test_game_timer_at_zero(self):
        self.context["timeRemaining"] = 0
        html = self.renderGame()

        self.assertIn('<span id="timer">0</span>', html)

    def test_game_starting_elevation(self):
        html = self.renderGame()

        self.assertIn('<span id="elevation">0</span>', html)
        self.assertIn('<span id="mountainHeight">2500</span>', html)

    def test_game_updated_elevation(self):
        self.context["elevation"] = 1200
        html = self.renderGame()

        self.assertIn('<span id="elevation">1200</span>', html)

    def test_game_answer_form(self):
        html = self.renderGame()

        self.assertIn('<form action="/submit" method="POST">', html)
        self.assertIn('name="answer"', html)
        self.assertIn('id="answer"', html)
        self.assertIn('for="answer"', html)
        self.assertIn("Submit Answer", html)

    def test_game_skip_form(self):
        html = self.renderGame()

        self.assertRegex(html, r'<form\b(?=[^>]*action="/skip")(?=[^>]*method="POST")[^>]*>')
        self.assertIn("Skip Question", html)

    def test_game_no_initial_feedback(self):
        html = self.renderGame()

        self.assertNotIn("Answer accepted", html)
        self.assertNotIn("Rarity:", html)
        self.assertNotIn("Elevation gained:", html)

    def test_game_accepted_answer_feedback(self):
        self.context.update({
            "message": "Answer accepted.",
            "accepted": True,
            "answer": "France",
            "rarity": "Common",
            "meters": 100,
            "elevation": 100
        })

        html = self.renderGame()

        self.assertIn("Answer accepted.", html)
        self.assertIn("Answer: France", html)
        self.assertIn("Rarity: Common", html)
        self.assertIn("Elevation gained: 100 m", html)

    def test_game_rejected_answer_feedback(self):
        self.context.update({
            "message": "Answer not recognized. Try again.",
            "accepted": False,
            "answer": "Invalid answer"
        })

        html = self.renderGame()

        self.assertIn("Answer not recognized. Try again.", html)
        self.assertNotIn("Rarity:", html)
        self.assertNotIn("Elevation gained:", html)
        self.assertNotIn("Answer: Invalid answer", html)

    def test_game_skipped_question_feedback(self):
        self.context.update({
            "message": "Question skipped.",
            "accepted": False
        })

        html = self.renderGame()

        self.assertIn("Question skipped.", html)
        self.assertNotIn("Rarity:", html)
        self.assertNotIn("Elevation gained:", html)

    def test_game_answer_html_escaping(self):
        self.context.update({
            "message": "Answer accepted.",
            "accepted": True,
            "answer": "<b>France</b>",
            "rarity": "Common",
            "meters": 100
        })

        html = self.renderGame()

        self.assertIn("&lt;b&gt;France&lt;/b&gt;", html)
        self.assertNotIn("<b>France</b>", html)

    def test_game_stylesheet(self):
        html = self.renderGame()

        self.assertIn('href="/static/css/style.css"', html)

    def test_game_javascript(self):
        html = self.renderGame()

        self.assertIn('src="/static/js/game.js"', html)
        self.assertIn("defer", html)


class TestResultsTemplate(unittest.TestCase):

    def setUp(self):
        self.context = {
            "summitReached": False,
            "elevation": 1800,
            "mountainHeight": 2500,
            "questionsAnswered": 8,
            "questionsUnanswered": 2,
            "averageResponseTime": 12.5,
            "rarityCounts": {
                "Common": 3,
                "Uncommon": 2,
                "Rare": 1,
                "Epic": 2,
                "Legendary": 0
            }
        }

    def renderResults(self):
        with app.test_request_context("/"):
            return render_template("results.html", **self.context)

    def test_results_template_title(self):
        html = self.renderResults()

        self.assertIn(
            "<title>Zenith - Expedition Results</title>",
            html
        )

    def test_results_summit_reached(self):
        self.context["summitReached"] = True
        self.context["elevation"] = 2500

        html = self.renderResults()

        self.assertIn("Summit Reached!", html)
        self.assertNotIn("Expedition Complete!", html)

    def test_results_expedition_complete(self):
        html = self.renderResults()

        self.assertIn('class="home-link" href="/"', html)
        self.assertNotIn("exitDialog", html)
        self.assertIn("Expedition Complete!", html)
        self.assertNotIn("Summit Reached!", html)

    def test_results_final_elevation(self):
        html = self.renderResults()

        self.assertIn("Final Elevation: 1800 / 2500 m", html)

    def test_results_maximum_elevation(self):
        self.context["summitReached"] = True
        self.context["elevation"] = 2500

        html = self.renderResults()

        self.assertIn("Final Elevation: 2500 / 2500 m", html)

    def test_results_zero_elevation(self):
        self.context["elevation"] = 0

        html = self.renderResults()

        self.assertIn("Final Elevation: 0 / 2500 m", html)

    def test_results_statistics_heading(self):
        html = self.renderResults()

        self.assertIn("Expedition Statistics", html)

    def test_results_questions_answered(self):
        html = self.renderResults()

        self.assertRegex(
            html,
            r"<dt>Questions Answered</dt>\s*<dd>8</dd>"
        )

    def test_results_questions_unanswered(self):
        html = self.renderResults()

        self.assertRegex(
            html,
            r"<dt>Questions Unanswered</dt>\s*<dd>2</dd>"
        )

    def test_results_average_response_time(self):
        html = self.renderResults()

        self.assertRegex(
            html,
            r"<dt>Average Response Time</dt>\s*"
            r"<dd>12\.5 seconds</dd>"
        )

    def test_results_rarity_breakdown(self):
        html = self.renderResults()

        self.assertIn("Rarity Breakdown", html)

        for rarity, count in self.context["rarityCounts"].items():
            with self.subTest(rarity=rarity):
                self.assertRegex(
                    html,
                    rf"<dt>{rarity}</dt>\s*<dd>{count}</dd>"
                )

    def test_results_all_questions_unanswered(self):
        self.context.update({
            "elevation": 0,
            "questionsAnswered": 0,
            "questionsUnanswered": 10,
            "averageResponseTime": 0,
            "rarityCounts": {
                "Common": 0,
                "Uncommon": 0,
                "Rare": 0,
                "Epic": 0,
                "Legendary": 0
            }
        })

        html = self.renderResults()

        self.assertRegex(
            html,
            r"<dt>Questions Answered</dt>\s*<dd>0</dd>"
        )
        self.assertRegex(
            html,
            r"<dt>Questions Unanswered</dt>\s*<dd>10</dd>"
        )

    def test_results_restart_form(self):
        html = self.renderResults()

        self.assertIn('<form action="/start" method="POST">', html)
        self.assertIn("Restart Expedition", html)

    def test_results_stylesheet(self):
        html = self.renderResults()

        self.assertIn('href="/static/css/style.css"', html)


class TestStaticFiles(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_stylesheet_available(self):
        with self.client.get("/static/css/style.css") as response:
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.mimetype, "text/css")

    def test_javascript_available(self):
        with self.client.get("/static/js/game.js") as response:
            self.assertEqual(response.status_code, 200)
            self.assertIn(
                response.mimetype,
                ("text/javascript", "application/javascript")
            )

class TestGameStateManagement(unittest.TestCase):

    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True

        self.addCleanup(
            setattr,
            app,
            "testing",
            self.originalTesting
        )

        # Isolate the active games dictionary for each test.
        self.gamesPatch = patch.dict(activeGames, {}, clear=True)
        self.gamesPatch.start()
        self.addCleanup(self.gamesPatch.stop)
        self.timersPatch = patch.dict(questionStartTimes, {}, clear=True)
        self.timersPatch.start()
        self.addCleanup(self.timersPatch.stop)
        self.feedbackPatch = patch.dict(gameFeedback, {}, clear=True)
        self.feedbackPatch.start()
        self.addCleanup(self.feedbackPatch.stop)

        # Create a shared question bank and independent game instances.
        self.questionBank = QuestionBank()
        self.gameA = Game(self.questionBank)
        self.gameB = Game(self.questionBank)

        self.gameIDA = "A100"
        self.gameIDB = "B200"

    def test_missing_session_identifier(self):
        with app.test_request_context("/"):
            result = getActiveGame()

            self.assertIsNone(result)

    def test_unknown_expedition_identifier(self):
        with app.test_request_context("/"):
            session["gameID"] = "UNKNOWN"

            result = getActiveGame()

            self.assertIsNone(result)

    def test_valid_expedition_identifier(self):
        activeGames[self.gameIDA] = self.gameA

        with app.test_request_context("/"):
            session["gameID"] = self.gameIDA

            result = getActiveGame()

            self.assertIs(result, self.gameA)

    def test_multiple_active_expeditions(self):
        activeGames[self.gameIDA] = self.gameA
        activeGames[self.gameIDB] = self.gameB

        with app.test_request_context("/"):
            session["gameID"] = self.gameIDB

            result = getActiveGame()

            self.assertIs(result, self.gameB)
            self.assertIsNot(result, self.gameA)

    def test_independent_browser_sessions(self):
        activeGames[self.gameIDA] = self.gameA
        activeGames[self.gameIDB] = self.gameB

        clientA = app.test_client()
        clientB = app.test_client()

        with clientA.session_transaction() as browserSession:
            browserSession["gameID"] = self.gameIDA

        with clientB.session_transaction() as browserSession:
            browserSession["gameID"] = self.gameIDB

        with clientA:
            clientA.get("/")
            resultA = getActiveGame()

        with clientB:
            clientB.get("/")
            resultB = getActiveGame()

        self.assertIs(resultA, self.gameA)
        self.assertIs(resultB, self.gameB)
        self.assertIsNot(resultA, resultB)

    def test_removed_expedition(self):
        activeGames[self.gameIDA] = self.gameA

        with app.test_request_context("/"):
            session["gameID"] = self.gameIDA

            self.assertIs(getActiveGame(), self.gameA)

            del activeGames[self.gameIDA]

            self.assertIsNone(getActiveGame())

class TestGameplayIntegration(unittest.TestCase):

    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True

        self.addCleanup(
            setattr,
            app,
            "testing",
            self.originalTesting
        )

        self.gamesPatch = patch.dict(activeGames, {}, clear=True)
        self.gamesPatch.start()
        self.addCleanup(self.gamesPatch.stop)
        self.timersPatch = patch.dict(questionStartTimes, {}, clear=True)
        self.timersPatch.start()
        self.addCleanup(self.timersPatch.stop)
        self.feedbackPatch = patch.dict(gameFeedback, {}, clear=True)
        self.feedbackPatch.start()
        self.addCleanup(self.feedbackPatch.stop)

        self.clockPatch = patch("app.monotonic", return_value=1000.0)
        self.clockPatch.start()
        self.addCleanup(self.clockPatch.stop)

        self.client = app.test_client()

    def test_question_bank_loaded(self):
        self.assertIsInstance(questionBank, QuestionBank)
        self.assertGreaterEqual(
            questionBank.getQuestionCount(),
            MAX_QUESTIONS
        )

    def test_homepage_configuration_values(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn(
            f"Answer up to {MAX_QUESTIONS} trivia questions.",
            html
        )
        self.assertIn(
            f"You have {QUESTION_TIME_LIMIT} seconds",
            html
        )
        self.assertIn(
            f"Reach {MOUNTAIN_HEIGHT:,} meters",
            html
        )

    def test_homepage_start_form(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn('<form class="start-form" action="/start" method="POST">', html)
        self.assertIn(
            '<button type="submit">Start Expedition</button>',
            html
        )

    def test_start_expedition_redirect(self):
        response = self.client.post("/start")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/game")

    def test_start_expedition_rejects_get(self):
        response = self.client.get("/start")

        self.assertEqual(response.status_code, 405)

    def test_start_expedition_creates_game(self):
        self.client.post("/start")

        self.assertEqual(len(activeGames), 1)

        game = next(iter(activeGames.values()))

        self.assertIsInstance(game, Game)

    def test_start_expedition_creates_session(self):
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            self.assertIn("gameID", browserSession)
            self.assertIsInstance(browserSession["gameID"], str)
            self.assertIn(browserSession["gameID"], activeGames)

    def test_new_expedition_initial_state(self):
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            gameID = browserSession["gameID"]

        game = activeGames[gameID]

        self.assertEqual(game.getQuestionNumber(), 1)
        self.assertEqual(
            game.getPlayerElevation(),
            STARTING_ELEVATION
        )
        self.assertFalse(game.isGameOver())
        self.assertFalse(game.isSummitReached())
        self.assertIsNotNone(game.getCurrentQuestion())
        self.assertEqual(game.getResults().getAnswerHistory(), [])

    def test_game_without_session_redirects_home(self):
        response = self.client.get("/game")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")

    def test_game_with_unknown_identifier_redirects_home(self):
        with self.client.session_transaction() as browserSession:
            browserSession["gameID"] = "UNKNOWN"

        response = self.client.get("/game")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")

    def test_game_without_current_question_redirects_home(self):
        activeGames["TEST"] = Game(questionBank)

        with self.client.session_transaction() as browserSession:
            browserSession["gameID"] = "TEST"

        response = self.client.get("/game")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")

    def test_game_route_rejects_post(self):
        response = self.client.post("/game")

        self.assertEqual(response.status_code, 405)

    def test_start_expedition_displays_gameplay_page(self):
        response = self.client.post(
            "/start",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.request.path, "/game")

        html = response.get_data(as_text=True)

        self.assertIn("Zenith - Expedition", html)
        self.assertIn("Submit Answer", html)
        self.assertIn("Skip Question", html)

    def test_game_displays_current_question(self):
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            game = activeGames[browserSession["gameID"]]

        response = self.client.get("/game")
        html = response.get_data(as_text=True)

        self.assertIn(
            f"Question 1 of {MAX_QUESTIONS}",
            html
        )
        self.assertIn(
            game.getCurrentQuestion().getQuestionText(),
            html
        )

    def test_game_displays_initial_timer(self):
        response = self.client.post(
            "/start",
            follow_redirects=True
        )

        html = response.get_data(as_text=True)

        self.assertIn(
            f'<span id="timer">{QUESTION_TIME_LIMIT}</span>',
            html
        )

    def test_game_displays_initial_elevation(self):
        response = self.client.post(
            "/start",
            follow_redirects=True
        )

        html = response.get_data(as_text=True)

        self.assertIn(
            f'<span id="elevation">{STARTING_ELEVATION}</span>',
            html
        )
        self.assertIn(
            f'<span id="mountainHeight">{MOUNTAIN_HEIGHT}</span>',
            html
        )

    def test_refresh_preserves_active_game(self):
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            originalID = browserSession["gameID"]

        originalGame = activeGames[originalID]

        self.client.get("/game")
        self.client.get("/game")

        with self.client.session_transaction() as browserSession:
            refreshedID = browserSession["gameID"]

        self.assertEqual(originalID, refreshedID)
        self.assertIs(activeGames[refreshedID], originalGame)
        self.assertEqual(len(activeGames), 1)

    def test_restart_creates_new_expedition(self):
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            originalID = browserSession["gameID"]

        originalGame = activeGames[originalID]

        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            newID = browserSession["gameID"]

        newGame = activeGames[newID]

        self.assertNotEqual(originalID, newID)
        self.assertIsNot(originalGame, newGame)
        self.assertEqual(newGame.getQuestionNumber(), 1)
        self.assertEqual(
            newGame.getPlayerElevation(),
            STARTING_ELEVATION
        )

    def test_independent_expedition_instances(self):
        clientA = app.test_client()
        clientB = app.test_client()

        clientA.post("/start")
        clientB.post("/start")

        with clientA.session_transaction() as sessionA:
            gameIDA = sessionA["gameID"]

        with clientB.session_transaction() as sessionB:
            gameIDB = sessionB["gameID"]

        self.assertNotEqual(gameIDA, gameIDB)
        self.assertIsNot(activeGames[gameIDA], activeGames[gameIDB])
        self.assertEqual(len(activeGames), 2)

    def test_independent_expedition_progression(self):
        clientA = app.test_client()
        clientB = app.test_client()

        clientA.post("/start")
        clientB.post("/start")

        with clientA.session_transaction() as sessionA:
            gameA = activeGames[sessionA["gameID"]]

        with clientB.session_transaction() as sessionB:
            gameB = activeGames[sessionB["gameID"]]

        gameA.skipQuestion(5.0)

        self.assertEqual(gameA.getQuestionNumber(), 2)
        self.assertEqual(gameB.getQuestionNumber(), 1)

        self.assertEqual(gameA.getResults().getQuestionsSkipped(), 1)
        self.assertEqual(gameB.getResults().getQuestionsSkipped(), 0)

        responseA = clientA.get("/game")
        responseB = clientB.get("/game")

        self.assertIn(
            f"Question 2 of {MAX_QUESTIONS}",
            responseA.get_data(as_text=True)
        )
        self.assertIn(
            f"Question 1 of {MAX_QUESTIONS}",
            responseB.get_data(as_text=True)
        )

class TestSubmissionIntegration(unittest.TestCase):

    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True

        self.addCleanup(
            setattr, app, "testing", self.originalTesting
        )

        self.gamesPatch = patch.dict(activeGames, {}, clear=True)
        self.gamesPatch.start()
        self.addCleanup(self.gamesPatch.stop)
        self.timersPatch = patch.dict(questionStartTimes, {}, clear=True)
        self.timersPatch.start()
        self.addCleanup(self.timersPatch.stop)
        self.feedbackPatch = patch.dict(gameFeedback, {}, clear=True)
        self.feedbackPatch.start()
        self.addCleanup(self.feedbackPatch.stop)

        self.clockPatch = patch("app.monotonic", return_value=1000.0)
        self.clockPatch.start()
        self.addCleanup(self.clockPatch.stop)

        self.client = app.test_client()
        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            self.gameID = browserSession["gameID"]

        self.game = activeGames[self.gameID]

    def submissionData(self, **overrides):
        data = {
            "gameID": self.gameID,
            "questionNumber": self.game.getQuestionNumber(),
            "answer": "France"
        }

        data.update(overrides)
        return data

    def test_hidden_form_identifiers(self):
        response = self.client.get("/game")
        html = response.get_data(as_text=True)

        self.assertEqual(
            html.count(
                f'name="gameID" value="{self.gameID}"'
            ),
            3  # Answer, skip and abandon
        )

        self.assertEqual(
            len(__import__("re").findall(
                r'name="questionNumber"\s+value="1"',
                html
            )),
            2
        )

    def test_valid_answer_submission(self):
        response = self.client.post(
            "/submit", data=self.submissionData()
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/game")
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(
            self.game.getResults().getQuestionsAnswered(), 1
        )

    def test_invalid_answer_submission(self):
        self.client.post(
            "/submit",
            data=self.submissionData(answer="XYZ")
        )

        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(self.game.getPlayerElevation(), 0)
        self.assertEqual(
            self.game.getResults().getAnswerHistory(), []
        )

    def test_blank_answer_submission(self):
        self.client.post(
            "/submit",
            data=self.submissionData(answer="   ")
        )

        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(self.game.getPlayerElevation(), 0)

    def test_answer_normalization(self):
        self.client.post(
            "/submit",
            data=self.submissionData(answer="  FRANCE  ")
        )

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_invalid_answer_retry(self):
        data = self.submissionData(answer="XYZ")
        self.client.post("/submit", data=data)

        data["answer"] = "France"
        self.client.post("/submit", data=data)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_skip_question(self):
        response = self.client.post(
            "/skip", data=self.submissionData()
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/game")
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 0)
        self.assertEqual(
            self.game.getResults().getQuestionsSkipped(), 1
        )

    def test_skip_preserves_elevation(self):
        self.client.post(
            "/submit", data=self.submissionData()
        )
        advanceFeedback(self.client, self.gameID)

        self.client.post(
            "/skip", data=self.submissionData()
        )

        self.assertEqual(self.game.getQuestionNumber(), 3)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_missing_game_identifier(self):
        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                data = self.submissionData()
                del data["gameID"]

                self.client.post(route, data=data)

                self.assertEqual(
                    self.game.getQuestionNumber(), 1
                )
                self.assertEqual(
                    self.game.getPlayerElevation(), 0
                )

    def test_missing_question_number(self):
        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                data = self.submissionData()
                del data["questionNumber"]

                self.client.post(route, data=data)

                self.assertEqual(
                    self.game.getQuestionNumber(), 1
                )

    def test_malformed_question_number(self):
        for route in ("/submit", "/skip"):
            for number in ("abc", "", "1.5", -1, 0, 2):
                with self.subTest(route=route, number=number):
                    self.client.post(
                        route,
                        data=self.submissionData(
                            questionNumber=number
                        )
                    )

                    self.assertEqual(
                        self.game.getQuestionNumber(), 1
                    )

    def test_incorrect_game_identifier(self):
        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                self.client.post(
                    route,
                    data=self.submissionData(
                        gameID="UNKNOWN"
                    )
                )

                self.assertEqual(
                    self.game.getQuestionNumber(), 1
                )

    def test_duplicate_answer_submission(self):
        data = self.submissionData()

        self.client.post("/submit", data=data)
        self.client.post("/submit", data=data)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(
            self.game.getResults().getQuestionsAnswered(), 1
        )

    def test_duplicate_skip_submission(self):
        data = self.submissionData()

        self.client.post("/skip", data=data)
        self.client.post("/skip", data=data)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(
            self.game.getResults().getQuestionsSkipped(), 1
        )

    def test_stale_skip_after_answer(self):
        data = self.submissionData()

        self.client.post("/submit", data=data)
        self.client.post("/skip", data=data)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(
            self.game.getResults().getQuestionsSkipped(), 0
        )

    def test_stale_answer_after_skip(self):
        data = self.submissionData()

        self.client.post("/skip", data=data)
        self.client.post("/submit", data=data)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 0)
        self.assertEqual(
            self.game.getResults().getQuestionsAnswered(), 0
        )

    def test_previous_expedition_submission(self):
        oldData = self.submissionData()

        self.client.post("/start")

        with self.client.session_transaction() as browserSession:
            newID = browserSession["gameID"]

        newGame = activeGames[newID]

        for route in ("/submit", "/skip"):
            self.client.post(route, data=oldData)

        self.assertEqual(newGame.getQuestionNumber(), 1)
        self.assertEqual(newGame.getPlayerElevation(), 0)
        self.assertEqual(
            newGame.getResults().getAnswerHistory(), []
        )

    def test_submission_without_active_game(self):
        client = app.test_client()

        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                response = client.post(
                    route, data=self.submissionData()
                )

                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.location, "/")

    def test_submission_routes_reject_get(self):
        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 405)

    def test_refresh_preserves_progress(self):
        self.client.post(
            "/submit", data=self.submissionData()
        )

        self.client.get("/game")
        self.client.get("/game")

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_question_limit_completion(self):
        for _ in range(MAX_QUESTIONS):
            self.client.post(
                "/skip", data=self.submissionData()
            )
            advanceFeedback(self.client, self.gameID)

        self.assertTrue(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(
            self.game.getResults().getQuestionsSkipped(),
            MAX_QUESTIONS
        )

        response = self.client.get("/game")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/results")

    def test_submission_after_completion(self):
        for _ in range(MAX_QUESTIONS):
            self.client.post(
                "/skip", data=self.submissionData()
            )
            advanceFeedback(self.client, self.gameID)

        originalHistory = list(
            self.game.getResults().getAnswerHistory()
        )

        for route in ("/submit", "/skip"):
            self.client.post(
                route,
                data=self.submissionData(questionNumber=0)
            )

        self.assertEqual(
            self.game.getResults().getAnswerHistory(),
            originalHistory
        )
        self.assertEqual(self.game.getPlayerElevation(), 0)

    def test_concurrent_next_starts_only_one_timer(self):
        data = self.submissionData()
        self.client.post("/submit", data=data)
        barrier = Barrier(2)

        def advance():
            client = app.test_client()
            with client.session_transaction() as browserSession:
                browserSession["gameID"] = self.gameID
            barrier.wait(timeout=5)
            return client.post("/next", data=data).location

        with patch("app.resetQuestionTimer", wraps=resetQuestionTimer) as reset:
            with ThreadPoolExecutor(max_workers=2) as executor:
                requests = [executor.submit(advance) for _ in range(2)]
                for response in requests:
                    self.assertEqual(response.result(), "/game")
            reset.assert_called_once_with(self.gameID)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertTrue(hasQuestionTimer(self.gameID))

    def test_concurrent_answer_and_skip(self):
        data = self.submissionData()
        barrier = Barrier(2)

        def sendRequest(route):
            client = app.test_client()

            with client.session_transaction() as browserSession:
                browserSession["gameID"] = self.gameID

            barrier.wait(timeout=5)

            return client.post(
                route, data=data
            ).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            answerFuture = executor.submit(
                sendRequest, "/submit"
            )
            skipFuture = executor.submit(
                sendRequest, "/skip"
            )

            self.assertEqual(answerFuture.result(), 302)
            self.assertEqual(skipFuture.result(), 302)

        self.assertEqual(self.game.getQuestionNumber(), 2)

        self.assertEqual(
            len(self.game.getResults().getAnswerHistory()),
            1
        )

        self.assertIn(
            self.game.getPlayerElevation(), (0, 100)
        )

    def test_summit_completion(self):
        answers = [
            "France",
            "Theremin",
            "Astatine",
            "Goblin shark",
            "Modern pentathlon",
            "Rambutan"
        ]

        expectedElevations = [
            100, 600, 1100, 1600, 2100, 2500
        ]

        for index, answer in enumerate(answers):
            self.assertFalse(self.game.isGameOver())

            response = self.client.post(
                "/submit",
                data=self.submissionData(answer=answer)
            )

            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.location, "/game")
            advanceFeedback(self.client, self.gameID)

            self.assertEqual(
                self.game.getPlayerElevation(),
                expectedElevations[index]
            )

        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())
        self.assertIsNone(self.game.getCurrentQuestion())

        self.assertEqual(
            self.game.getPlayerElevation(),
            MOUNTAIN_HEIGHT
        )

        self.assertEqual(
            self.game.getResults().getQuestionsAnswered(),
            len(answers)
        )

        self.assertLess(
            len(answers),
            MAX_QUESTIONS
        )

        originalHistory = list(
            self.game.getResults().getAnswerHistory()
        )

        for route in ("/submit", "/skip"):
            self.client.post(
                route,
                data=self.submissionData(
                    questionNumber=0,
                    answer="Python"
                )
            )

        self.assertEqual(
            self.game.getResults().getAnswerHistory(),
            originalHistory
        )

        self.assertEqual(
            self.game.getPlayerElevation(),
            MOUNTAIN_HEIGHT
        )

        response = self.client.get("/game")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/results")

class TestTimerIntegration(unittest.TestCase):
    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True
        self.addCleanup(setattr, app, "testing", self.originalTesting)
        for mapping in (activeGames, questionStartTimes, gameFeedback):
            patcher = patch.dict(mapping, {}, clear=True)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.currentTime = 1000.0
        clock = patch("app.monotonic", side_effect=lambda: self.currentTime)
        clock.start()
        self.addCleanup(clock.stop)
        self.client = app.test_client()
        self.client.post("/start")
        with self.client.session_transaction() as browserSession:
            self.gameID = browserSession["gameID"]
        self.game = activeGames[self.gameID]

    def advanceTime(self, seconds):
        self.currentTime += seconds

    def submissionData(self, **overrides):
        data = {"gameID": self.gameID,
                "questionNumber": self.game.getQuestionNumber(),
                "answer": "France"}
        data.update(overrides)
        return data

    def submit(self, route="/submit", **overrides):
        return self.client.post(route, data=self.submissionData(**overrides))

    def assertTimerDisplay(self, seconds):
        self.assertIn(f'<span id="timer">{seconds}</span>',
                      self.client.get("/game").get_data(as_text=True))

    def assertTimerReset(self):
        self.assertEqual(questionStartTimes[self.gameID], self.currentTime)
        self.assertEqual(getRemainingTime(self.gameID), QUESTION_TIME_LIMIT)

    def assertExpired(self):
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 0)
        self.assertEqual(self.game.getResults().getQuestionsAnswered(), 0)
        self.assertEqual(self.game.getResults().getQuestionsSkipped(), 1)

    def test_timer_initialized_on_start(self):
        self.assertEqual(questionStartTimes[self.gameID], 1000.0)

    def test_has_question_timer(self):
        self.assertTrue(hasQuestionTimer(self.gameID))
        self.assertFalse(hasQuestionTimer("UNKNOWN"))

    def test_reset_question_timer(self):
        self.advanceTime(10)
        resetQuestionTimer(self.gameID)
        self.assertTimerReset()
        self.assertEqual(getElapsedTime(self.gameID), 0)

    def test_clear_question_timer(self):
        clearQuestionTimer(self.gameID)
        self.assertFalse(hasQuestionTimer(self.gameID))

    def test_clear_missing_timer(self):
        clearQuestionTimer("UNKNOWN")
        self.assertFalse(hasQuestionTimer("UNKNOWN"))

    def test_initial_elapsed_time(self):
        self.assertEqual(getElapsedTime(self.gameID), 0)

    def test_elapsed_time_calculation(self):
        self.advanceTime(12.5)
        self.assertAlmostEqual(getElapsedTime(self.gameID), 12.5)

    def test_initial_remaining_time(self):
        self.assertEqual(getRemainingTime(self.gameID), QUESTION_TIME_LIMIT)

    def test_remaining_time_calculation(self):
        self.advanceTime(12.5)
        self.assertAlmostEqual(getRemainingTime(self.gameID), 17.5)

    def test_remaining_time_at_expiration(self):
        self.advanceTime(QUESTION_TIME_LIMIT)
        self.assertEqual(getRemainingTime(self.gameID), 0)

    def test_remaining_time_never_negative(self):
        self.advanceTime(45)
        self.assertEqual(getRemainingTime(self.gameID), 0)

    def test_response_time_calculation(self):
        self.advanceTime(8.5)
        self.assertAlmostEqual(getResponseTime(self.gameID), 8.5)

    def test_response_time_capped(self):
        self.advanceTime(45)
        self.assertEqual(getResponseTime(self.gameID), QUESTION_TIME_LIMIT)

    def test_review_excludes_wait_and_blocks_future_submissions(self):
        self.advanceTime(4)
        self.submit()
        self.advanceTime(300)
        self.submit(answer="Theremin")
        self.submit("/skip")
        for _ in range(2):
            html = self.client.get("/game").get_data(as_text=True)
            self.assertIn("Question 1 of 10", html)
            self.assertIn("Name a country in Europe.", html)
            self.assertIn("Next Question", html)
            self.assertNotIn('id="timer"', html)
            self.assertNotIn('action="/submit"', html)
            self.assertNotIn(self.game.getCurrentQuestion().getQuestionText(), html)
            self.assertFalse(hasQuestionTimer(self.gameID))
        advanceFeedback(self.client, self.gameID)
        self.assertTimerReset()
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(getGameFeedback(self.gameID), {})
        self.advanceTime(8)
        self.submit("/skip")
        self.assertEqual(self.game.getResults().getAverageResponseTime(), 6)

    def test_next_requires_pending_matching_feedback(self):
        self.assertEqual(self.client.get("/next").status_code, 405)
        data = self.submissionData()
        self.submit(answer="XYZ")
        self.client.post("/next", data=data)
        self.assertEqual(questionStartTimes[self.gameID], 1000)
        self.submit("/skip")
        for stale in ({}, dict(data, gameID="other"), dict(data, questionNumber=2)):
            self.client.post("/next", data=stale)
            self.assertFalse(hasQuestionTimer(self.gameID))
        self.client.post("/next", data=data)
        self.advanceTime(9)
        self.client.post("/next", data=data)
        self.assertEqual(getRemainingTime(self.gameID), QUESTION_TIME_LIMIT - 9)
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.submit("/skip")
        self.client.post("/next", data=data)
        self.assertTrue(getGameFeedback(self.gameID)["pending"])

    def test_initial_timer_display(self):
        self.assertTimerDisplay(30)

    def test_timer_display_after_elapsed_time(self):
        self.advanceTime(10)
        self.assertTimerDisplay(20)

    def test_fractional_remaining_time_rounds_up(self):
        self.advanceTime(10.5)
        self.assertTimerDisplay(20)

    def test_expired_timer_display(self):
        self.advanceTime(35)
        self.assertTimerDisplay(0)
        self.assertEqual(self.game.getQuestionNumber(), 1)

    def test_refresh_preserves_timer(self):
        self.advanceTime(10)
        self.assertTimerDisplay(20)
        self.advanceTime(5)
        self.assertTimerDisplay(15)
        self.assertEqual(questionStartTimes[self.gameID], 1000.0)

    def test_invalid_answer_preserves_timer(self):
        self.advanceTime(10)
        self.submit(answer="XYZ")
        self.assertEqual(questionStartTimes[self.gameID], 1000.0)
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(getRemainingTime(self.gameID), 20)

    def test_blank_answer_preserves_timer(self):
        self.advanceTime(5)
        self.submit(answer="   ")
        self.assertEqual(questionStartTimes[self.gameID], 1000.0)
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(getRemainingTime(self.gameID), 25)

    def test_next_after_accepted_answer_resets_timer(self):
        self.advanceTime(10)
        self.submit()
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertFalse(hasQuestionTimer(self.gameID))
        advanceFeedback(self.client, self.gameID)
        self.assertTimerReset()

    def test_accepted_answer_records_response_time(self):
        self.advanceTime(7.5)
        self.submit()
        self.assertAlmostEqual(self.game.getResults().getAverageResponseTime(), 7.5)

    def test_next_after_manual_skip_resets_timer(self):
        self.advanceTime(8)
        self.submit("/skip")
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertFalse(hasQuestionTimer(self.gameID))
        advanceFeedback(self.client, self.gameID)
        self.assertTimerReset()

    def test_manual_skip_records_response_time(self):
        self.advanceTime(6.5)
        self.submit("/skip")
        self.assertAlmostEqual(self.game.getResults().getAverageResponseTime(), 6.5)

    def test_answer_just_before_expiration(self):
        self.advanceTime(29.999)
        self.submit()
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(self.game.getResults().getQuestionsAnswered(), 1)
        self.assertEqual(self.game.getResults().getQuestionsSkipped(), 0)

    def test_answer_at_exact_expiration(self):
        self.advanceTime(QUESTION_TIME_LIMIT)
        self.submit()
        self.assertExpired()

    def test_answer_after_expiration(self):
        self.advanceTime(35)
        self.submit()
        self.assertExpired()

    def test_invalid_answer_after_expiration(self):
        self.advanceTime(35)
        self.submit(answer="XYZ")
        self.assertExpired()

    def test_blank_answer_after_expiration(self):
        self.advanceTime(35)
        self.submit(answer="")
        self.assertExpired()

    def test_expired_answer_records_capped_time(self):
        self.advanceTime(45)
        self.submit()
        self.assertEqual(self.game.getResults().getAverageResponseTime(), QUESTION_TIME_LIMIT)

    def test_expired_skip_records_capped_time(self):
        self.advanceTime(45)
        self.submit("/skip")
        self.assertEqual(self.game.getResults().getAverageResponseTime(), QUESTION_TIME_LIMIT)

    def test_next_after_expiration_resets_timer(self):
        self.advanceTime(35)
        self.submit()
        self.assertFalse(hasQuestionTimer(self.gameID))
        advanceFeedback(self.client, self.gameID)
        self.assertTimerReset()

    def test_expiration_preserves_previous_elevation(self):
        self.advanceTime(5)
        self.submit()
        advanceFeedback(self.client, self.gameID)
        self.advanceTime(35)
        self.submit(answer="Theremin")
        self.assertEqual(self.game.getQuestionNumber(), 3)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_invalid_retry_cannot_bypass_expiration(self):
        self.advanceTime(25)
        self.submit(answer="XYZ")
        self.advanceTime(6)
        self.submit()
        self.assertExpired()

    def test_stale_submission_preserves_new_timer(self):
        self.advanceTime(5)
        self.submit()
        advanceFeedback(self.client, self.gameID)
        self.advanceTime(10)
        for route in ("/submit", "/skip"):
            self.submit(route, questionNumber=1)
            self.assertEqual(questionStartTimes[self.gameID], 1005.0)
            self.assertEqual(self.game.getQuestionNumber(), 2)

    def test_duplicate_expiration_does_not_skip_twice(self):
        self.advanceTime(35)
        self.submit()
        advanceFeedback(self.client, self.gameID)
        self.advanceTime(2)
        self.submit("/skip", questionNumber=1)
        self.assertExpired()
        self.assertEqual(questionStartTimes[self.gameID], 1035.0)

    def test_stale_submission_cannot_skip_expired_question(self):
        self.advanceTime(5)
        self.submit()
        advanceFeedback(self.client, self.gameID)
        self.advanceTime(35)
        for route in ("/submit", "/skip"):
            self.submit(route, questionNumber=1)
            self.assertEqual(self.game.getQuestionNumber(), 2)
            self.assertEqual(self.game.getResults().getQuestionsSkipped(), 0)

    def test_independent_expedition_timers(self):
        self.advanceTime(10)
        clientB = app.test_client()
        clientB.post("/start")
        with clientB.session_transaction() as browserSession:
            gameIDB = browserSession["gameID"]
        self.assertEqual(getRemainingTime(self.gameID), 20)
        self.assertEqual(getRemainingTime(gameIDB), 30)

    def test_timer_reset_does_not_affect_other_game(self):
        clientB = app.test_client()
        clientB.post("/start")
        with clientB.session_transaction() as browserSession:
            gameIDB = browserSession["gameID"]
        self.advanceTime(10)
        self.submit()
        self.assertFalse(hasQuestionTimer(self.gameID))
        advanceFeedback(self.client, self.gameID)
        self.assertTimerReset()
        self.assertEqual(getRemainingTime(gameIDB), 20)
        self.assertEqual(questionStartTimes[gameIDB], 1000.0)

    def test_restart_creates_new_timer(self):
        self.advanceTime(15)
        self.client.post("/start")
        with self.client.session_transaction() as browserSession:
            newID = browserSession["gameID"]
        self.assertNotEqual(newID, self.gameID)
        self.assertEqual(questionStartTimes[newID], self.currentTime)
        self.assertEqual(getRemainingTime(newID), QUESTION_TIME_LIMIT)

    def test_timer_cleared_at_question_limit(self):
        for _ in range(MAX_QUESTIONS):
            self.advanceTime(2)
            self.submit("/skip")
            advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isGameOver())
        self.assertFalse(hasQuestionTimer(self.gameID))

    def test_timer_cleared_at_summit(self):
        for answer in ("France", "Theremin", "Astatine", "Goblin shark", "Modern pentathlon", "Rambutan"):
            self.advanceTime(2)
            self.submit(answer=answer)
            advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())
        self.assertFalse(hasQuestionTimer(self.gameID))

    def test_timer_cleared_after_final_expiration(self):
        for _ in range(MAX_QUESTIONS):
            self.advanceTime(35)
            self.submit()
            advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isGameOver())
        self.assertFalse(hasQuestionTimer(self.gameID))
        self.assertEqual(self.game.getResults().getQuestionsSkipped(), MAX_QUESTIONS)

    def test_completed_game_cannot_recreate_timer(self):
        for _ in range(MAX_QUESTIONS):
            self.submit("/skip")
            advanceFeedback(self.client, self.gameID)
        for route in ("/submit", "/skip"):
            self.submit(route, questionNumber=0)
            self.assertFalse(hasQuestionTimer(self.gameID))

    def test_game_route_with_missing_timer(self):
        clearQuestionTimer(self.gameID)
        response = self.client.get("/game")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")
        self.assertFalse(hasQuestionTimer(self.gameID))

    def test_answer_submission_with_missing_timer(self):
        clearQuestionTimer(self.gameID)
        response = self.submit()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(self.game.getPlayerElevation(), 0)

    def test_skip_submission_with_missing_timer(self):
        clearQuestionTimer(self.gameID)
        response = self.submit("/skip")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/")
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertFalse(hasQuestionTimer(self.gameID))


class TestFeedbackIntegration(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, app, "testing", app.testing)
        app.testing = True
        for mapping in (activeGames, questionStartTimes, gameFeedback):
            patcher = patch.dict(mapping, {}, clear=True)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.currentTime = 1000.0
        clock = patch("app.monotonic", side_effect=lambda: self.currentTime)
        clock.start()
        self.addCleanup(clock.stop)
        self.client = app.test_client()
        self.client.post("/start")
        self.gameID = self.sessionID(self.client)
        self.game = activeGames[self.gameID]

    def sessionID(self, client):
        with client.session_transaction() as browserSession:
            return browserSession["gameID"]

    def submit(self, route="/submit", **overrides):
        data = {"gameID": self.gameID,
                "questionNumber": self.game.getQuestionNumber(),
                "answer": "France"}
        data.update(overrides)
        return self.client.post(route, data=data, follow_redirects=True)

    def test_home_dialog_during_question_and_feedback(self):
        for route in (None, "/submit", "/skip"):
            if route:
                self.submit(route, answer="invalid")
            html = self.html()
            self.assertIn('id="openExit"', html)
            self.assertIn('action="/abandon" method="POST"', html)
            self.assertIn('type="button" id="cancelExit"', html)

    def test_home_get_preserves_running_deadline(self):
        self.currentTime += 5
        self.client.get("/")
        self.assertEqual(self.client.get("/abandon").status_code, 405)
        self.assertEqual(getRemainingTime(self.gameID), QUESTION_TIME_LIMIT - 5)
        self.assertIs(activeGames[self.gameID], self.game)

    def test_abandon_removes_timer_and_session(self):
        response = self.client.post("/abandon", data={"gameID": self.gameID})
        self.assertEqual(response.location, "/")
        self.assertNotIn(self.gameID, questionStartTimes)
        self.assertNotIn(self.gameID, activeGames)
        with self.client.session_transaction() as browserSession:
            self.assertNotIn("gameID", browserSession)
        self.assertEqual(self.client.get("/game").location, "/")

    def test_abandon_pending_feedback(self):
        self.submit()
        self.assertTrue(gameFeedback[self.gameID]["pending"])
        self.client.post("/abandon", data={"gameID": self.gameID})
        self.assertNotIn(self.gameID, gameFeedback)
        self.assertNotIn(self.gameID, activeGames)

    def test_missing_and_stale_abandon_preserve_new_game(self):
        self.client.post("/start")
        newID = self.sessionID(self.client)
        for data in ({}, {"gameID": self.gameID}):
            self.client.post("/abandon", data=data)
            self.assertEqual(self.sessionID(self.client), newID)
            self.assertIn(newID, activeGames)
            self.assertIn(newID, questionStartTimes)

    def test_abandon_is_session_specific(self):
        other = app.test_client()
        other.post("/start")
        otherID = self.sessionID(other)
        other.post("/abandon", data={"gameID": self.gameID})
        self.assertIn(otherID, activeGames)
        self.assertIn(self.gameID, activeGames)
        other.post("/abandon", data={"gameID": otherID})
        self.assertNotIn(otherID, activeGames)
        self.assertIs(activeGames[self.gameID], self.game)

    def test_final_feedback_home_needs_no_confirmation(self):
        for number in range(1, MAX_QUESTIONS + 1):
            self.submit("/skip")
            if number < MAX_QUESTIONS:
                advanceFeedback(self.client, self.gameID)
        self.assertIn('class="home-link" href="/"', self.html())
        self.assertNotIn("exitDialog", self.html())
        self.client.post("/abandon", data={"gameID": self.gameID})
        self.assertIn(self.gameID, activeGames)
        self.assertIn("View Results", self.html())

    def html(self, client=None):
        return (client or self.client).get("/game").get_data(as_text=True)

    def assertNoReward(self, html):
        for text in ("<p>Answer:", "Rarity:", "Elevation gained:"):
            self.assertNotIn(text, html)

    def test_store_feedback(self):
        data = {"message": "Example"}
        setGameFeedback(self.gameID, data)
        self.assertEqual(gameFeedback[self.gameID], data)

    def test_retrieve_feedback(self):
        setGameFeedback(self.gameID, {"message": "Example"})
        self.assertEqual(getGameFeedback(self.gameID), {"message": "Example"})

    def test_missing_feedback_returns_empty_dictionary(self):
        self.assertEqual(getGameFeedback("UNKNOWN"), {})
        self.assertNotIn("UNKNOWN", gameFeedback)

    def test_retrieval_does_not_remove_feedback(self):
        setGameFeedback(self.gameID, {"message": "Example"})
        getGameFeedback(self.gameID)
        self.assertIn(self.gameID, gameFeedback)

    def test_store_replaces_previous_feedback(self):
        setGameFeedback(self.gameID, {"message": "Old", "answer": "France"})
        setGameFeedback(self.gameID, {"message": "New"})
        self.assertEqual(getGameFeedback(self.gameID), {"message": "New"})

    def test_clear_feedback(self):
        setGameFeedback(self.gameID, {"message": "Example"})
        clearGameFeedback(self.gameID)
        self.assertNotIn(self.gameID, gameFeedback)

    def test_clear_missing_feedback(self):
        clearGameFeedback("UNKNOWN")
        self.assertEqual(gameFeedback, {})

    def test_clear_preserves_other_feedback(self):
        setGameFeedback(self.gameID, {"message": "A"})
        setGameFeedback("OTHER", {"message": "B"})
        clearGameFeedback(self.gameID)
        self.assertEqual(gameFeedback, {"OTHER": {"message": "B"}})

    def test_initial_feedback_absent(self):
        self.assertNotIn(self.gameID, gameFeedback)
        html = self.html()
        for message in ("Answer accepted.", "Answer not recognized.", "Question skipped.", "Time&#39;s up!"):
            self.assertNotIn(message, html)
        self.assertNoReward(html)

    def test_accepted_feedback_stored(self):
        self.submit()
        self.assertEqual(getGameFeedback(self.gameID), {
            "accepted": True, "message": "Answer accepted.",
            "rarity": "Common", "meters": 100, "elevation": 100,
            "answer": "France", "pending": True, "questionNumber": 1,
            "questionText": "Name a country in Europe.",
            "previousElevation": 0, "expired": False})

    def test_accepted_feedback_rendered(self):
        html = self.submit().get_data(as_text=True)
        for text in ("Answer accepted.", "Answer: France", "Rarity: Common", "Elevation gained: 100 m", '<span id="elevation">100</span>'):
            self.assertIn(text, html)

    def test_accepted_feedback_preserves_trimmed_input(self):
        self.submit(answer="  FRANCE  ")
        self.assertEqual(getGameFeedback(self.gameID)["answer"], "FRANCE")

    def test_invalid_feedback_stored_and_rendered(self):
        html = self.submit(answer="XYZ").get_data(as_text=True)
        feedback = getGameFeedback(self.gameID)
        self.assertFalse(feedback["accepted"])
        self.assertNotIn("answer", feedback)
        self.assertIn("Answer not recognized. Try again.", html)
        self.assertNoReward(html)
        self.assertEqual(self.game.getQuestionNumber(), 1)

    def test_blank_feedback(self):
        html = self.submit(answer="   ").get_data(as_text=True)
        self.assertFalse(getGameFeedback(self.gameID)["accepted"])
        self.assertIn("Answer not recognized. Try again.", html)
        self.assertNoReward(html)

    def test_manual_skip_feedback(self):
        self.currentTime += 5
        html = self.submit("/skip").get_data(as_text=True)
        self.assertTrue(getGameFeedback(self.gameID)["skipped"])
        self.assertIn("Question skipped.", html)
        self.assertNoReward(html)

    def test_skip_just_before_deadline(self):
        self.currentTime += QUESTION_TIME_LIMIT - 0.001
        self.submit("/skip")
        self.assertEqual(getGameFeedback(self.gameID)["message"], "Question skipped.")

    def assertTimeoutFeedback(self, response):
        from html import unescape
        feedback = getGameFeedback(self.gameID)
        self.assertEqual(feedback["message"], "Time's up!")
        self.assertTrue(feedback["skipped"])
        self.assertNotIn("answer", feedback)
        html = unescape(response.get_data(as_text=True))
        self.assertIn("Time's up!", html)
        self.assertNotIn("Question skipped.", html)
        self.assertNoReward(html)
        self.assertEqual(self.game.getPlayerElevation(), 0)

    def test_skip_at_deadline_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT
        self.assertTimeoutFeedback(self.submit("/skip"))

    def test_skip_after_deadline_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT + 5
        self.assertTimeoutFeedback(self.submit("/skip"))

    def test_answer_at_deadline_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT
        self.assertTimeoutFeedback(self.submit())

    def test_late_valid_answer_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT + 5
        self.assertTimeoutFeedback(self.submit())

    def test_late_invalid_answer_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT + 5
        self.assertTimeoutFeedback(self.submit(answer="XYZ"))

    def test_late_blank_answer_feedback(self):
        self.currentTime += QUESTION_TIME_LIMIT + 5
        self.assertTimeoutFeedback(self.submit(answer=""))

    def test_feedback_persists_across_refreshes(self):
        self.submit()
        original = getGameFeedback(self.gameID).copy()
        for _ in range(3):
            self.assertIn("Answer: France", self.html())
            self.assertEqual(getGameFeedback(self.gameID), original)

    def test_invalid_feedback_persists(self):
        self.submit(answer="XYZ")
        self.assertIn("Answer not recognized. Try again.", self.html())

    def test_invalid_replaces_accepted_feedback(self):
        self.submit()
        advanceFeedback(self.client, self.gameID)
        html = self.submit(answer="XYZ").get_data(as_text=True)
        self.assertIn("Answer not recognized. Try again.", html)
        self.assertNotIn("Answer accepted.", html)
        self.assertNoReward(html)
        self.assertNotIn("answer", getGameFeedback(self.gameID))

    def test_accepted_replaces_invalid_feedback(self):
        self.submit(answer="XYZ")
        html = self.submit().get_data(as_text=True)
        self.assertIn("Answer: France", html)
        self.assertNotIn("Answer not recognized.", html)

    def test_skip_replaces_accepted_feedback(self):
        self.submit()
        advanceFeedback(self.client, self.gameID)
        html = self.submit("/skip").get_data(as_text=True)
        self.assertIn("Question skipped.", html)
        self.assertNoReward(html)
        self.assertEqual(self.game.getPlayerElevation(), 100)

    def test_timeout_replaces_invalid_feedback(self):
        self.submit(answer="XYZ")
        self.currentTime += QUESTION_TIME_LIMIT
        self.assertTimeoutFeedback(self.submit("/skip"))
        self.assertNotIn("Answer not recognized.", self.html())

    def test_restart_removes_old_feedback(self):
        self.submit()
        self.client.post("/start")
        newID = self.sessionID(self.client)
        self.assertNotEqual(newID, self.gameID)
        self.assertNotIn(self.gameID, gameFeedback)
        self.assertNotIn(newID, gameFeedback)
        self.assertNoReward(self.html())

    def test_independent_browser_feedback(self):
        other = app.test_client()
        other.post("/start")
        otherID = self.sessionID(other)
        self.submit()
        self.assertNotIn("Answer accepted.", self.html(other))
        other.post("/skip", data={"gameID": otherID, "questionNumber": 1})
        self.assertIn("Question skipped.", self.html(other))
        self.assertIn("Answer: France", self.html())
        self.client.post("/start")
        self.assertIn("Question skipped.", self.html(other))

    def test_stale_requests_preserve_feedback(self):
        self.submit()
        original = getGameFeedback(self.gameID).copy()
        for route in ("/submit", "/skip"):
            self.submit(route, questionNumber=1)
            self.assertEqual(getGameFeedback(self.gameID), original)

    def test_duplicate_skip_preserves_feedback(self):
        self.submit("/skip")
        original = getGameFeedback(self.gameID).copy()
        self.currentTime += QUESTION_TIME_LIMIT
        self.submit("/skip", questionNumber=1)
        self.assertEqual(getGameFeedback(self.gameID), original)

    def test_wrong_identifier_preserves_feedback(self):
        self.submit()
        original = getGameFeedback(self.gameID).copy()
        for route in ("/submit", "/skip"):
            self.submit(route, gameID="UNKNOWN")
            self.assertEqual(getGameFeedback(self.gameID), original)

    def test_previous_expedition_request_does_not_create_feedback(self):
        self.submit()
        self.client.post("/start")
        for route in ("/submit", "/skip"):
            self.submit(route, questionNumber=1)
        self.assertEqual(gameFeedback, {})

    def test_missing_timer_preserves_feedback(self):
        self.submit()
        original = getGameFeedback(self.gameID).copy()
        clearQuestionTimer(self.gameID)
        for route in ("/submit", "/skip"):
            self.submit(route)
            self.assertEqual(getGameFeedback(self.gameID), original)

    def test_final_skip_feedback_retained(self):
        for _ in range(MAX_QUESTIONS):
            self.submit("/skip")
            if not self.game.isGameOver():
                advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isGameOver())
        self.assertEqual(getGameFeedback(self.gameID)["message"], "Question skipped.")
        original = getGameFeedback(self.gameID).copy()
        self.submit(questionNumber=0)
        self.assertEqual(getGameFeedback(self.gameID), original)

    def test_final_timeout_feedback_retained(self):
        for _ in range(MAX_QUESTIONS):
            self.currentTime += QUESTION_TIME_LIMIT
            self.submit("/skip")
            if not self.game.isGameOver():
                advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isGameOver())
        self.assertEqual(getGameFeedback(self.gameID)["message"], "Time's up!")

    def test_summit_feedback_reports_actual_capped_gain(self):
        for answer in ("France", "Theremin", "Astatine", "Goblin shark", "Modern pentathlon", "Rambutan"):
            self.submit(answer=answer)
            if not self.game.isGameOver():
                advanceFeedback(self.client, self.gameID)
        self.assertTrue(self.game.isSummitReached())
        feedback = getGameFeedback(self.gameID)
        self.assertEqual(feedback["answer"], "Rambutan")
        self.assertEqual(feedback["meters"], 400)
        self.assertEqual(feedback["elevation"], MOUNTAIN_HEIGHT)



class TestExpeditionResultsIntegration(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, app, "testing", app.testing)
        app.testing = True
        for mapping in (activeGames, questionStartTimes, gameFeedback):
            patcher = patch.dict(mapping, {}, clear=True)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.currentTime = 1000.0
        clock = patch("app.monotonic", side_effect=lambda: self.currentTime)
        clock.start()
        self.addCleanup(clock.stop)
        self.client = app.test_client()
        self.client.post("/start")
        self.gameID = self.sessionID(self.client)
        self.game = activeGames[self.gameID]

    def sessionID(self, client):
        with client.session_transaction() as browserSession:
            return browserSession["gameID"]

    def submit(self, route="/skip", answer="", seconds=2):
        self.currentTime += seconds
        response = self.client.post(route, data={
            "gameID": self.gameID,
            "questionNumber": self.game.getQuestionNumber(),
            "answer": answer
        })
        self.assertRedirect(response, "/game")
        if self.game.isGameOver():
            html = self.client.get("/game").get_data(as_text=True)
            self.assertIn("View Results", html)
            feedback = getGameFeedback(self.gameID)
            self.assertIn(feedback["questionText"], html)
            if feedback.get("accepted"):
                self.assertIn("Answer: " + answer, html)
                self.assertIn(f'+{feedback["meters"]} m', html)
            elif feedback["expired"]:
                self.assertIn("Time&#39;s up!", html)
            else:
                self.assertIn("Question skipped.", html)
            self.assertNotIn('id="timer"', html)
            self.assertRedirect(self.client.get("/results"), "/game")
        return advanceFeedback(self.client, self.gameID)

    def finish(self, count=MAX_QUESTIONS):
        for _ in range(count):
            response = self.submit()
        return response

    def summit(self):
        for answer in ("France", "Theremin", "Astatine", "Goblin shark",
                       "Modern pentathlon", "Rambutan"):
            response = self.submit("/submit", answer)
        return response

    def resultsHTML(self):
        response = self.client.get("/results")
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def assertStat(self, html, label, value):
        import re
        self.assertRegex(html, rf"<dt>{re.escape(label)}</dt>\s*<dd>{re.escape(str(value))}</dd>")

    def assertRedirect(self, response, path):
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, path)

    def test_results_without_session(self):
        self.assertRedirect(app.test_client().get("/results"), "/")

    def test_results_unknown_session(self):
        with self.client.session_transaction() as browserSession:
            browserSession["gameID"] = "UNKNOWN"
        self.assertRedirect(self.client.get("/results"), "/")

    def test_results_rejects_post(self):
        self.assertEqual(self.client.post("/results").status_code, 405)

    def test_unfinished_results_redirect(self):
        self.assertRedirect(self.client.get("/results"), "/game")

    def test_unfinished_results_preserves_state(self):
        self.submit("/submit", "France")
        timer = questionStartTimes[self.gameID]
        feedback = getGameFeedback(self.gameID).copy()
        self.assertRedirect(self.client.get("/results"), "/game")
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getPlayerElevation(), 100)
        self.assertEqual(questionStartTimes[self.gameID], timer)
        self.assertEqual(getGameFeedback(self.gameID), feedback)

    def test_final_skip_redirect(self):
        self.assertRedirect(self.finish(), "/results")

    def test_final_answer_at_question_limit_redirect(self):
        self.finish(MAX_QUESTIONS - 1)
        self.assertRedirect(self.submit("/submit", "Kakapo"), "/results")
        html = self.resultsHTML()
        self.assertIn("Expedition Complete!", html)
        self.assertIn("Final Elevation: 500 / 2500 m", html)
        self.assertIn("Answer: Kakapo", html)
        self.assertStat(html, "Questions Answered", 1)
        self.assertStat(html, "Questions Unanswered", 9)

    def test_summit_redirect(self):
        self.assertRedirect(self.summit(), "/results")

    def test_completed_game_redirect(self):
        self.finish()
        self.assertRedirect(self.client.get("/game"), "/results")

    def test_all_skipped_results(self):
        self.finish()
        html = self.resultsHTML()
        self.assertIn('class="home-link" href="/"', html)
        self.assertNotIn("exitDialog", html)
        self.assertIn("Expedition Complete!", html)
        self.assertNotIn("Summit Reached!", html)
        self.assertIn("Final Elevation: 0 / 2500 m", html)
        self.assertStat(html, "Questions Answered", 0)
        self.assertStat(html, "Questions Unanswered", MAX_QUESTIONS)
        for rarity in ("Common", "Uncommon", "Rare", "Epic", "Legendary"):
            self.assertStat(html, rarity, 0)

    def test_summit_results(self):
        self.summit()
        html = self.resultsHTML()
        self.assertIn("Summit Reached!", html)
        self.assertNotIn("Expedition Complete!", html)
        self.assertIn("Final Elevation: 2500 / 2500 m", html)
        self.assertStat(html, "Questions Answered", 6)
        self.assertStat(html, "Questions Unanswered", 0)
        for rarity, count in (("Common", 1), ("Uncommon", 0), ("Rare", 0),
                              ("Epic", 0), ("Legendary", 5)):
            self.assertStat(html, rarity, count)

    def test_average_response_time_includes_skips(self):
        self.submit("/submit", "France", seconds=12)
        self.finish(MAX_QUESTIONS - 1)
        self.assertStat(self.resultsHTML(), "Average Response Time", "3.0 seconds")

    def test_average_response_time_rounded(self):
        self.submit("/submit", "France", seconds=3.234)
        self.finish(MAX_QUESTIONS - 1)
        self.assertStat(self.resultsHTML(), "Average Response Time", "2.12 seconds")

    def test_final_skip_feedback(self):
        self.finish()
        html = self.resultsHTML()
        self.assertIn("Final Question Feedback", html)
        self.assertIn("Question skipped.", html)
        for text in ("<p>Answer:", "Rarity:", "Elevation gained:"):
            self.assertNotIn(text, html)

    def test_final_timeout_via_skip(self):
        from html import unescape
        self.finish(MAX_QUESTIONS - 1)
        self.assertRedirect(self.submit(seconds=QUESTION_TIME_LIMIT), "/results")
        html = unescape(self.resultsHTML())
        self.assertIn("Time's up!", html)
        self.assertNotIn("Question skipped.", html)
        self.assertStat(html, "Questions Unanswered", MAX_QUESTIONS)

    def test_final_timeout_via_answer(self):
        from html import unescape
        self.finish(MAX_QUESTIONS - 1)
        self.assertRedirect(self.submit("/submit", "Kakapo", seconds=35), "/results")
        html = unescape(self.resultsHTML())
        self.assertIn("Time's up!", html)
        self.assertNotIn("Answer: Kakapo", html)
        self.assertStat(html, "Questions Answered", 0)
        self.assertStat(html, "Average Response Time", "4.8 seconds")

    def test_final_summit_feedback_capped_gain(self):
        self.summit()
        html = self.resultsHTML()
        for text in ("Final Question Feedback", "Answer accepted.", "Answer: Rambutan",
                     "Rarity: Legendary", "Elevation gained: 400 m"):
            self.assertIn(text, html)
        self.assertEqual(html.count('id="feedback"'), 1)
        self.assertEqual(html.count("Final Question Feedback"), 1)

    def test_missing_feedback_hides_section(self):
        self.finish()
        clearGameFeedback(self.gameID)
        html = self.resultsHTML()
        self.assertNotIn("Final Question Feedback", html)
        self.assertNotIn('id="feedback"', html)

    def test_results_refresh_preserves_statistics_and_feedback(self):
        self.summit()
        original = self.resultsHTML()
        history = list(self.game.getResults().getAnswerHistory())
        feedback = getGameFeedback(self.gameID).copy()
        self.currentTime += 100
        self.assertEqual(self.resultsHTML(), original)
        self.assertEqual(self.game.getResults().getAnswerHistory(), history)
        self.assertEqual(getGameFeedback(self.gameID), feedback)
        self.assertFalse(hasQuestionTimer(self.gameID))

    def test_duplicate_final_submissions_preserve_results(self):
        self.finish(MAX_QUESTIONS - 1)
        data = {"gameID": self.gameID, "questionNumber": MAX_QUESTIONS, "answer": "Kakapo"}
        self.client.post("/submit", data=data)
        advanceFeedback(self.client, self.gameID)
        original = self.resultsHTML()
        history = list(self.game.getResults().getAnswerHistory())
        feedback = getGameFeedback(self.gameID).copy()
        for route in ("/submit", "/skip"):
            with self.subTest(route=route):
                self.assertRedirect(self.client.post(route, data=data), "/results")
                self.assertEqual(self.resultsHTML(), original)
                self.assertEqual(self.game.getResults().getAnswerHistory(), history)
                self.assertEqual(getGameFeedback(self.gameID), feedback)
                self.assertFalse(hasQuestionTimer(self.gameID))

    def test_restart_resets_results_and_feedback(self):
        self.summit()
        self.assertRedirect(self.client.post("/start"), "/game")
        newID = self.sessionID(self.client)
        self.assertNotEqual(newID, self.gameID)
        newGame = activeGames[newID]
        self.assertEqual(newGame.getResults().getAnswerHistory(), [])
        self.assertEqual(newGame.getPlayerElevation(), STARTING_ELEVATION)
        self.assertEqual(newGame.getQuestionNumber(), 1)
        self.assertEqual(getRemainingTime(newID), QUESTION_TIME_LIMIT)
        self.assertEqual(getGameFeedback(newID), {})
        self.assertRedirect(self.client.get("/results"), "/game")

    def test_results_session_isolation(self):
        other = app.test_client()
        other.post("/start")
        otherID = self.sessionID(other)
        self.summit()
        original = self.resultsHTML()
        self.assertRedirect(other.get("/results"), "/game")
        for number in range(1, MAX_QUESTIONS + 1):
            other.post("/skip", data={"gameID": otherID, "questionNumber": number})
            advanceFeedback(other, otherID)
        html = other.get("/results").get_data(as_text=True)
        self.assertIn("Final Elevation: 0 / 2500 m", html)
        self.assertNotIn("Answer: Rambutan", html)
        self.assertEqual(self.resultsHTML(), original)
        other.post("/start")
        self.assertEqual(self.resultsHTML(), original)


if __name__ == "__main__":
    unittest.main()
