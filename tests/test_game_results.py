import unittest
from src.game_results import GameResults
from src.config import RARITY_REWARDS


# Unit tests for expedition history and gameplay statistics.
class TestGameResults(unittest.TestCase):

    # Create a fresh GameResults object before each test.
    def setUp(self):
        self.results = GameResults()

    # GR01 - Verify that the initial answer history is empty.
    def test_initial_answer_history(self):
        self.assertEqual(self.results.getAnswerHistory(), [])

    # GR02 - Verify that accepted answers are recorded correctly.
    def test_record_answer(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.5)

        expected = {
            "questionID": 1,
            "answer": "France",
            "rarity": "Common",
            "meters": 100,
            "responseTime": 4.5,
            "skipped": False
        }

        self.assertEqual(self.results.getAnswerHistory(), [expected])

    # GR03 - Verify that skipped questions are recorded correctly.
    def test_record_skip(self):
        self.results.recordSkip(1, 2.5)

        expected = {
            "questionID": 1,
            "answer": None,
            "rarity": None,
            "meters": 0,
            "responseTime": 2.5,
            "skipped": True
        }

        self.assertEqual(self.results.getAnswerHistory(), [expected])

    # GR04 - Verify that answer history preserves insertion order.
    def test_answer_history_order(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.5)
        self.results.recordSkip(2, 2.0)
        self.results.recordAnswer(3, "Gold", "Uncommon", 200, 3.5)

        history = self.results.getAnswerHistory()

        self.assertEqual(len(history), 3)
        self.assertEqual(history[0]["questionID"], 1)
        self.assertEqual(history[1]["questionID"], 2)
        self.assertEqual(history[2]["questionID"], 3)

    # GR05 - Verify that external changes do not affect stored records.
    def test_answer_history_defensive_copy(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.5)

        history = self.results.getAnswerHistory()
        history[0]["answer"] = "Modified"
        history.append({})

        originalHistory = self.results.getAnswerHistory()

        self.assertEqual(len(originalHistory), 1)
        self.assertEqual(originalHistory[0]["answer"], "France")

    # GR06 - Verify the total number of answered questions.
    def test_questions_answered(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.5)
        self.results.recordSkip(2, 2.0)
        self.results.recordAnswer(3, "Gold", "Uncommon", 200, 3.5)

        self.assertEqual(self.results.getQuestionsAnswered(), 2)

    # GR07 - Verify the total number of skipped questions.
    def test_questions_skipped(self):
        self.results.recordSkip(1, 2.0)
        self.results.recordAnswer(2, "Guitar", "Common", 100, 3.0)
        self.results.recordSkip(3, 1.5)

        self.assertEqual(self.results.getQuestionsSkipped(), 2)

    # GR08 - Verify that empty history returns zero average response time.
    def test_empty_average_response_time(self):
        self.assertEqual(self.results.getAverageResponseTime(), 0.0)

    # GR09 - Verify average response time includes skipped questions.
    def test_average_response_time(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.0)
        self.results.recordSkip(2, 3.0)
        self.results.recordAnswer(3, "Gold", "Uncommon", 200, 8.0)

        self.assertAlmostEqual(
            self.results.getAverageResponseTime(), 5.0
        )

    # GR10 - Verify all rarity counts begin at zero.
    def test_empty_rarity_breakdown(self):
        expected = {rarity: 0 for rarity in RARITY_REWARDS}

        self.assertEqual(self.results.getRarityBreakdown(), expected)

    # GR11 - Verify that each rarity is counted correctly.
    def test_rarity_breakdown(self):
        self.results.recordAnswer(1, "France", "Common", 100, 4.0)
        self.results.recordAnswer(2, "Guitar", "Common", 100, 3.0)
        self.results.recordAnswer(3, "Gold", "Uncommon", 200, 5.0)
        self.results.recordAnswer(4, "Stingray", "Rare", 300, 6.0)
        self.results.recordAnswer(5, "Badminton", "Epic", 400, 7.0)
        self.results.recordAnswer(6, "Durian", "Legendary", 500, 8.0)

        expected = {
            "Common": 2,
            "Uncommon": 1,
            "Rare": 1,
            "Epic": 1,
            "Legendary": 1
        }

        self.assertEqual(self.results.getRarityBreakdown(), expected)

    # GR12 - Verify skipped questions do not affect rarity counts.
    def test_skipped_questions_excluded_from_rarity(self):
        self.results.recordSkip(1, 2.0)
        self.results.recordSkip(2, 3.0)
        self.results.recordAnswer(3, "Gold", "Uncommon", 200, 4.0)

        expected = {rarity: 0 for rarity in RARITY_REWARDS}
        expected["Uncommon"] = 1

        self.assertEqual(self.results.getRarityBreakdown(), expected)

    # GR13 - Verify separate expeditions maintain independent histories.
    def test_independent_game_results(self):
        otherResults = GameResults()

        self.results.recordAnswer(1, "France", "Common", 100, 4.5)

        self.assertEqual(len(self.results.getAnswerHistory()), 1)
        self.assertEqual(otherResults.getAnswerHistory(), [])


if __name__ == "__main__":
    unittest.main()