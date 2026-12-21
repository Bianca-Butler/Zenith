import unittest
from unittest.mock import patch

from src.game import Game
from src.question import Question
from src.question_bank import QuestionBank
from src.game_results import GameResults
from src.data_loader import loadQuestions
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, STARTING_ELEVATION
from src.main import main


# Verify integration between Zenith's core gameplay components.
class TestCoreIntegration(unittest.TestCase):

    # Load the production question bank and initialize an expedition.
    def setUp(self):
        self.questionBank = loadQuestions()
        self.game = Game(self.questionBank)
        self.game.startGame()

    # CI01 - Verify JSON loading and game initialization.
    def test_game_initialization(self):
        self.assertIsInstance(self.questionBank, QuestionBank)
        self.assertIsInstance(self.game.getCurrentQuestion(), Question)
        self.assertIsInstance(self.game.getResults(), GameResults)

        self.assertGreaterEqual(
            self.questionBank.getQuestionCount(), MAX_QUESTIONS
        )

        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(self.game.getPlayerElevation(), STARTING_ELEVATION)
        self.assertFalse(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())

    # CI02 - Complete an expedition using ten Common answers.
    def test_complete_expedition(self):
        answers = [
            "france",
            "guitar",
            "oxygen",
            "shark",
            "basketball",
            "apple",
            "python",
            "earth",
            "california",
            "bald eagle"
        ]

        for number, answer in enumerate(answers, start=1):
            self.assertFalse(self.game.isGameOver())
            self.assertEqual(self.game.getQuestionNumber(), number)

            feedback = self.game.submitAnswer(answer, 3.0)

            self.assertTrue(feedback["accepted"])
            self.assertEqual(feedback["rarity"], "Common")
            self.assertEqual(feedback["meters"], 100)
            self.assertEqual(feedback["elevation"], number * 100)

        self.assertTrue(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())
        self.assertEqual(self.game.getPlayerElevation(), 1000)
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(self.game.getResults().getQuestionsAnswered(), 10)

    # CI03 - Verify Legendary answers allow early summit completion.
    def test_early_summit_completion(self):
        answers = [
            "san marino",
            "theremin",
            "astatine",
            "goblin shark",
            "modern pentathlon"
        ]

        for answer in answers:
            feedback = self.game.submitAnswer(answer, 4.0)

            self.assertTrue(feedback["accepted"])
            self.assertEqual(feedback["rarity"], "Legendary")

        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())
        self.assertEqual(self.game.getPlayerElevation(), MOUNTAIN_HEIGHT)
        self.assertEqual(self.game.getResults().getQuestionsAnswered(), 5)
        self.assertIsNone(self.game.getCurrentQuestion())

    # CI04 - Verify capitalization and surrounding whitespace are normalized.
    def test_answer_normalization(self):
        feedback = self.game.submitAnswer("   FrAnCe   ", 2.5)

        self.assertTrue(feedback["accepted"])
        self.assertEqual(feedback["rarity"], "Common")
        self.assertEqual(feedback["meters"], 100)
        self.assertEqual(self.game.getQuestionNumber(), 2)

        feedback = self.game.submitAnswer("  GUITAR  ", 3.5)

        self.assertTrue(feedback["accepted"])
        self.assertEqual(self.game.getPlayerElevation(), 200)

    # CI05 - Verify unrecognized answers allow retries without penalties.
    def test_unrecognized_answer_retries(self):
        invalidAnswers = ["pizza", "", "   ", "12345"]

        for answer in invalidAnswers:
            feedback = self.game.submitAnswer(answer, 2.0)

            self.assertFalse(feedback["accepted"])
            self.assertEqual(self.game.getQuestionNumber(), 1)
            self.assertEqual(self.game.getPlayerElevation(), 0)
            self.assertEqual(self.game.getResults().getAnswerHistory(), [])

        feedback = self.game.submitAnswer("France", 10.0)

        self.assertTrue(feedback["accepted"])
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(self.game.getResults().getQuestionsAnswered(), 1)
        self.assertEqual(self.game.getResults().getAverageResponseTime(), 10.0)

    # CI06 - Verify mixed accepted answers and skipped questions.
    def test_mixed_expedition(self):
        self.game.submitAnswer("france", 2.0)
        self.game.skipQuestion(3.0)
        self.game.submitAnswer("gold", 4.0)
        self.game.skipQuestion(5.0)
        self.game.submitAnswer("badminton", 6.0)

        results = self.game.getResults()
        history = results.getAnswerHistory()

        self.assertEqual(results.getQuestionsAnswered(), 3)
        self.assertEqual(results.getQuestionsSkipped(), 2)
        self.assertEqual(len(history), 5)
        self.assertEqual(self.game.getPlayerElevation(), 700)
        self.assertEqual(self.game.getQuestionNumber(), 6)

        self.assertEqual(
            [record["questionID"] for record in history],
            [1, 2, 3, 4, 5]
        )

        self.assertTrue(history[1]["skipped"])
        self.assertTrue(history[3]["skipped"])

    # CI07 - Verify elevation rewards cannot exceed the summit.
    def test_summit_elevation_cap(self):
        answers = [
            "san marino",
            "theremin",
            "astatine",
            "goblin shark",
            "badminton"
        ]

        for answer in answers:
            self.game.submitAnswer(answer, 3.0)

        self.assertEqual(self.game.getPlayerElevation(), 2400)
        self.assertFalse(self.game.isGameOver())

        feedback = self.game.submitAnswer("durian", 4.0)

        self.assertEqual(feedback["rarity"], "Legendary")
        self.assertEqual(feedback["meters"], 100)
        self.assertEqual(feedback["elevation"], MOUNTAIN_HEIGHT)

        history = self.game.getResults().getAnswerHistory()

        self.assertEqual(history[-1]["meters"], 100)
        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())

    # CI08 - Verify expedition statistics and rarity distribution.
    def test_expedition_statistics(self):
        self.game.submitAnswer("france", 2.0)
        self.game.submitAnswer("violin", 4.0)
        self.game.submitAnswer("neon", 6.0)
        self.game.submitAnswer("narwhal", 8.0)
        self.game.submitAnswer("modern pentathlon", 10.0)

        results = self.game.getResults()

        expectedBreakdown = {
            "Common": 1,
            "Uncommon": 1,
            "Rare": 1,
            "Epic": 1,
            "Legendary": 1
        }

        self.assertEqual(results.getRarityBreakdown(), expectedBreakdown)
        self.assertEqual(results.getQuestionsAnswered(), 5)
        self.assertEqual(results.getQuestionsSkipped(), 0)
        self.assertAlmostEqual(results.getAverageResponseTime(), 6.0)
        self.assertEqual(self.game.getPlayerElevation(), 1500)

        totalGain = sum(
            record["meters"] for record in results.getAnswerHistory()
        )

        self.assertEqual(totalGain, self.game.getPlayerElevation())

    # CI09 - Verify unrecognized answers do not reset the response timer.
    def test_response_timer_across_retries(self):
        responses = ["pizza", "france"] + ["skip"] * 9 + ["no"]

        # First question starts at 100 seconds.
        # Invalid submission occurs at 102 seconds.
        # Accepted submission occurs at 107 seconds.
        timestamps = [100.0, 102.0, 107.0]

        # Assign one second to each remaining skipped question.
        for i in range(9):
            timestamps.extend([110.0 + i * 2, 111.0 + i * 2])

        with (
            patch("src.main.Game", return_value=self.game),
            patch("builtins.input", side_effect=responses),
            patch("builtins.print"),
            patch("src.main.time.perf_counter", side_effect=timestamps)
        ):
            main()

        history = self.game.getResults().getAnswerHistory()

        self.assertEqual(len(history), 10)
        self.assertEqual(history[0]["answer"], "france")
        self.assertAlmostEqual(history[0]["responseTime"], 7.0)
        self.assertAlmostEqual(history[1]["responseTime"], 1.0)
        self.assertEqual(self.game.getResults().getQuestionsSkipped(), 9)

    # CI10 - Verify replay resets all expedition state.
    def test_expedition_replay(self):
        self.game.submitAnswer("san marino", 5.0)
        self.game.skipQuestion(3.0)

        self.game.startGame()

        results = self.game.getResults()

        self.assertEqual(self.game.getPlayerElevation(), STARTING_ELEVATION)
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertFalse(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())

        self.assertEqual(results.getAnswerHistory(), [])
        self.assertEqual(results.getQuestionsAnswered(), 0)
        self.assertEqual(results.getQuestionsSkipped(), 0)
        self.assertEqual(results.getAverageResponseTime(), 0.0)
        self.assertEqual(sum(results.getRarityBreakdown().values()), 0)

        feedback = self.game.submitAnswer("france", 2.0)

        self.assertTrue(feedback["accepted"])
        self.assertEqual(self.game.getPlayerElevation(), 100)

    # CI11 - Verify an expedition can finish with all questions skipped.
    def test_fully_skipped_expedition(self):
        for _ in range(MAX_QUESTIONS):
            feedback = self.game.skipQuestion(2.0)

            self.assertTrue(feedback["skipped"])
            self.assertEqual(feedback["meters"], 0)

        results = self.game.getResults()

        self.assertTrue(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())
        self.assertEqual(self.game.getPlayerElevation(), STARTING_ELEVATION)
        self.assertEqual(results.getQuestionsAnswered(), 0)
        self.assertEqual(results.getQuestionsSkipped(), MAX_QUESTIONS)
        self.assertAlmostEqual(results.getAverageResponseTime(), 2.0)
        self.assertEqual(sum(results.getRarityBreakdown().values()), 0)

    # CI12 - Prevent additional gameplay after reaching the summit.
    def test_no_gameplay_after_summit(self):
        answers = [
            "san marino",
            "theremin",
            "astatine",
            "goblin shark",
            "modern pentathlon"
        ]

        for answer in answers:
            self.game.submitAnswer(answer, 3.0)

        self.assertTrue(self.game.isGameOver())

        originalHistory = self.game.getResults().getAnswerHistory()

        answerFeedback = self.game.submitAnswer("apple", 2.0)
        skipFeedback = self.game.skipQuestion(2.0)

        self.assertFalse(answerFeedback["accepted"])
        self.assertFalse(skipFeedback["skipped"])
        self.assertEqual(self.game.getPlayerElevation(), MOUNTAIN_HEIGHT)
        self.assertIsNone(self.game.getCurrentQuestion())

        self.assertEqual(
            self.game.getResults().getAnswerHistory(),
            originalHistory
        )


if __name__ == "__main__":
    unittest.main()