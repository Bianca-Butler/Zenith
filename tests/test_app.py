import unittest

from flask import render_template

from app import app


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

        self.assertIn('<form action="/skip" method="POST">', html)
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


if __name__ == "__main__":
    unittest.main()