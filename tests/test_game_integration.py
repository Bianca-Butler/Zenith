import unittest
from src.game import Game
from src.question import Question
from src.question_bank import QuestionBank
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT


# Integration tests for Game and GameResults.
class TestGameIntegration(unittest.TestCase):

    # Initialize a populated question bank and start a new expedition.
    def setUp(self):
        self.questionBank = QuestionBank()

        for i in range(MAX_QUESTIONS):
            question = Question(
                i + 1,
                "Test question",
                "Testing",
                {
                    "common": "Common",
                    "uncommon": "Uncommon",
                    "rare": "Rare",
                    "epic": "Epic",
                    "legendary": "Legendary"
                }
            )

            self.questionBank.addQuestion(question)

        self.game = Game(self.questionBank)
        self.game.startGame()

    # GI01 - Verify a new expedition starts with empty statistics.
    def test_initial_expedition_results(self):
        results = self.game.getResults()

        self.assertEqual(results.getAnswerHistory(), [])
        self.assertEqual(results.getQuestionsAnswered(), 0)
        self.assertEqual(results.getQuestionsSkipped(), 0)
        self.assertEqual(results.getAverageResponseTime(), 0.0)

    # GI02 - Verify accepted answers automatically update results.
    def test_accepted_answer_recorded(self):
        self.game.submitAnswer("rare", 4.5)

        results = self.game.getResults()
        history = results.getAnswerHistory()

        self.assertEqual(len(history), 1)
        self.assertEqual(results.getQuestionsAnswered(), 1)
        self.assertEqual(history[0]["questionID"], 1)
        self.assertEqual(history[0]["answer"], "rare")
        self.assertEqual(history[0]["rarity"], "Rare")
        self.assertEqual(history[0]["meters"], 300)
        self.assertFalse(history[0]["skipped"])

    # GI03 - Verify skipped questions automatically update results.
    def test_skipped_question_recorded(self):
        self.game.skipQuestion(2.5)

        results = self.game.getResults()
        history = results.getAnswerHistory()

        self.assertEqual(len(history), 1)
        self.assertEqual(results.getQuestionsSkipped(), 1)
        self.assertEqual(history[0]["questionID"], 1)
        self.assertIsNone(history[0]["answer"])
        self.assertIsNone(history[0]["rarity"])
        self.assertEqual(history[0]["meters"], 0)
        self.assertTrue(history[0]["skipped"])

    # GI04 - Verify unrecognized answers do not create records.
    def test_unrecognized_answer_not_recorded(self):
        self.game.submitAnswer("invalid", 3.0)
        self.game.submitAnswer("", 4.0)
        self.game.submitAnswer("   ", 5.0)

        results = self.game.getResults()

        self.assertEqual(results.getAnswerHistory(), [])
        self.assertEqual(results.getQuestionsAnswered(), 0)
        self.assertEqual(results.getQuestionsSkipped(), 0)
        self.assertEqual(self.game.getQuestionNumber(), 1)

    # GI05 - Verify response times are recorded correctly.
    def test_response_times_recorded(self):
        self.game.submitAnswer("common", 4.0)
        self.game.skipQuestion(2.0)
        self.game.submitAnswer("epic", 9.0)

        results = self.game.getResults()
        history = results.getAnswerHistory()

        self.assertEqual(history[0]["responseTime"], 4.0)
        self.assertEqual(history[1]["responseTime"], 2.0)
        self.assertEqual(history[2]["responseTime"], 9.0)
        self.assertAlmostEqual(results.getAverageResponseTime(), 5.0)

    # GI06 - Verify restarting an expedition resets all statistics.
    def test_restart_resets_results(self):
        self.game.submitAnswer("legendary", 5.0)
        self.game.skipQuestion(2.0)

        self.game.startGame()

        results = self.game.getResults()

        self.assertEqual(results.getAnswerHistory(), [])
        self.assertEqual(results.getQuestionsAnswered(), 0)
        self.assertEqual(results.getQuestionsSkipped(), 0)
        self.assertEqual(results.getAverageResponseTime(), 0.0)
        self.assertEqual(sum(results.getRarityBreakdown().values()), 0)

    # GI07 - Verify the actual elevation gained respects the summit cap.
    def test_summit_cap_recorded(self):
        for _ in range(4):
            self.game.submitAnswer("legendary", 3.0)

        self.game.submitAnswer("epic", 3.0)
        self.game.submitAnswer("legendary", 3.0)

        history = self.game.getResults().getAnswerHistory()

        self.assertEqual(history[-1]["rarity"], "Legendary")
        self.assertEqual(history[-1]["meters"], 100)
        self.assertEqual(self.game.getPlayerElevation(), MOUNTAIN_HEIGHT)
        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())

    # GI08 - Verify completed expeditions reject additional records.
    def test_no_records_after_game_over(self):
        for _ in range(MAX_QUESTIONS):
            self.game.skipQuestion(2.0)

        self.assertTrue(self.game.isGameOver())

        originalHistory = self.game.getResults().getAnswerHistory()

        self.game.submitAnswer("legendary", 3.0)
        self.game.skipQuestion(2.0)

        updatedHistory = self.game.getResults().getAnswerHistory()

        self.assertEqual(len(originalHistory), MAX_QUESTIONS)
        self.assertEqual(updatedHistory, originalHistory)

    # GI09 - Verify mixed gameplay produces accurate statistics.
    def test_mixed_gameplay_statistics(self):
        self.game.submitAnswer("common", 2.0)
        self.game.submitAnswer("invalid", 3.0)
        self.game.submitAnswer("rare", 6.0)
        self.game.skipQuestion(4.0)
        self.game.submitAnswer("epic", 8.0)

        results = self.game.getResults()

        expectedBreakdown = {
            "Common": 1,
            "Uncommon": 0,
            "Rare": 1,
            "Epic": 1,
            "Legendary": 0
        }

        self.assertEqual(len(results.getAnswerHistory()), 4)
        self.assertEqual(results.getQuestionsAnswered(), 3)
        self.assertEqual(results.getQuestionsSkipped(), 1)
        self.assertEqual(results.getRarityBreakdown(), expectedBreakdown)
        self.assertAlmostEqual(results.getAverageResponseTime(), 5.0)
        self.assertEqual(self.game.getPlayerElevation(), 800)


if __name__ == "__main__":
    unittest.main()