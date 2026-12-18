import unittest

from src.game import Game
from src.question import Question
from src.question_bank import QuestionBank
from src.config import (
    MAX_QUESTIONS,
    MOUNTAIN_HEIGHT,
    STARTING_ELEVATION,
    RARITY_REWARDS
)


class TestGame(unittest.TestCase):

    def setUp(self):
        # Create a fresh question bank before each test.
        self.questionBank = QuestionBank()

        # Provide all five rarity tiers for predictable testing.
        self.acceptedAnswers = {
            "france": "Common",
            "portugal": "Uncommon",
            "estonia": "Rare",
            "andorra": "Epic",
            "san marino": "Legendary"
        }

        # Populate the bank with sample Question objects.
        for questionID in range(1, MAX_QUESTIONS + 1):
            question = Question(
                questionID,
                f"Sample question {questionID}",
                "Geography",
                self.acceptedAnswers
            )

            self.questionBank.addQuestion(question)

        # Create a fresh Game object.
        self.game = Game(self.questionBank)

    # G01 - Verify initial game state and expedition initialization.
    def test_game_initialization(self):
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(self.game.getQuestionNumber(), 0)
        self.assertFalse(self.game.isGameOver())

        self.game.startGame()

        self.assertEqual(
            self.game._player.getElevation(),
            STARTING_ELEVATION
        )
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertFalse(self.game.isSummitReached())
        self.assertFalse(self.game.isGameOver())

    # G02 - Verify current question retrieval and numbering.
    def test_current_question(self):
        self.game.startGame()

        currentQuestion = self.game.getCurrentQuestion()

        self.assertIsInstance(currentQuestion, Question)
        self.assertEqual(currentQuestion.getQuestionID(), 1)
        self.assertEqual(self.game.getQuestionNumber(), 1)

    # G03 - Verify elevation rewards for all five rarity tiers.
    def test_rarity_rewards(self):
        for answer, rarity in self.acceptedAnswers.items():
            with self.subTest(answer=answer, rarity=rarity):
                self.game.startGame()

                feedback = self.game.submitAnswer(answer, 5.0)

                self.assertTrue(feedback["accepted"])
                self.assertEqual(feedback["rarity"], rarity)
                self.assertEqual(
                    feedback["meters"],
                    RARITY_REWARDS[rarity]
                )
                self.assertEqual(
                    feedback["elevation"],
                    STARTING_ELEVATION + RARITY_REWARDS[rarity]
                )

    # G04 - Verify advancement after an accepted answer.
    def test_question_advancement(self):
        self.game.startGame()

        self.game.submitAnswer("france", 5.0)

        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(
            self.game.getCurrentQuestion().getQuestionID(),
            2
        )

        self.game.submitAnswer("estonia", 8.0)

        self.assertEqual(self.game.getQuestionNumber(), 3)
        self.assertEqual(
            self.game._player.getElevation(),
            400
        )

    # G05 - Verify unrecognized answers allow another attempt.
    def test_unrecognized_answer(self):
        self.game.startGame()

        originalQuestion = self.game.getCurrentQuestion()

        feedback = self.game.submitAnswer("canada", 4.0)

        self.assertFalse(feedback["accepted"])
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertIs(
            self.game.getCurrentQuestion(),
            originalQuestion
        )
        self.assertEqual(
            self.game._player.getElevation(),
            STARTING_ELEVATION
        )

        # Verify that a subsequent recognized answer is accepted.
        feedback = self.game.submitAnswer("france", 8.0)

        self.assertTrue(feedback["accepted"])
        self.assertEqual(self.game.getQuestionNumber(), 2)
        self.assertEqual(feedback["elevation"], 100)

    # G06 - Verify skipping advances without awarding elevation.
    def test_skip_question(self):
        self.game.startGame()

        self.game.submitAnswer("estonia", 5.0)

        feedback = self.game.skipQuestion(10.0)

        self.assertTrue(feedback["skipped"])
        self.assertIsNone(feedback["rarity"])
        self.assertEqual(feedback["meters"], 0)
        self.assertEqual(feedback["elevation"], 300)
        self.assertEqual(self.game.getQuestionNumber(), 3)

    # G07 - Duplicate request protection is deferred until
    # question-specific submission tracking is implemented.

    # G08 - Verify completion after the maximum question count.
    def test_question_limit(self):
        self.game.startGame()

        for _ in range(MAX_QUESTIONS - 1):
            self.game.skipQuestion(5.0)

        self.assertFalse(self.game.isGameOver())
        self.assertEqual(
            self.game.getQuestionNumber(),
            MAX_QUESTIONS
        )

        self.game.skipQuestion(5.0)

        self.assertTrue(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(self.game.getQuestionNumber(), 0)

    # G09 - Verify early completion when the summit is reached.
    def test_early_summit(self):
        self.game.startGame()

        for _ in range(5):
            self.game.submitAnswer("san marino", 5.0)

        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(
            self.game._player.getElevation(),
            MOUNTAIN_HEIGHT
        )

    # G10 - Prevent further gameplay after completion.
    def test_submission_after_completion(self):
        self.game.startGame()

        for _ in range(5):
            self.game.submitAnswer("san marino", 5.0)

        answerFeedback = self.game.submitAnswer("france", 2.0)
        skipFeedback = self.game.skipQuestion(2.0)

        self.assertFalse(answerFeedback["accepted"])
        self.assertFalse(skipFeedback["skipped"])
        self.assertTrue(self.game.isGameOver())
        self.assertEqual(
            self.game._player.getElevation(),
            MOUNTAIN_HEIGHT
        )

    # G11 - Verify that restarting resets expedition state.
    def test_game_restart(self):
        self.game.startGame()

        for _ in range(5):
            self.game.submitAnswer("san marino", 5.0)

        self.assertTrue(self.game.isGameOver())

        self.game.startGame()

        self.assertFalse(self.game.isGameOver())
        self.assertFalse(self.game.isSummitReached())
        self.assertEqual(self.game.getQuestionNumber(), 1)
        self.assertEqual(
            self.game._player.getElevation(),
            STARTING_ELEVATION
        )
        self.assertEqual(
            self.game.getCurrentQuestion().getQuestionID(),
            1
        )

    # G12 - Reject empty and whitespace-only answers without advancing.
    def test_empty_answers(self):
        self.game.startGame()

        for answer in ["", " ", "   ", "\t", "\n"]:
            with self.subTest(answer=answer):
                feedback = self.game.submitAnswer(answer, 2.0)

                self.assertFalse(feedback["accepted"])
                self.assertEqual(self.game.getQuestionNumber(), 1)
                self.assertEqual(
                    self.game._player.getElevation(),
                    STARTING_ELEVATION
                )

    # G13 - Verify actual elevation gained at the summit cap.
    def test_actual_elevation_gain(self):
        self.game.startGame()

        # Reach 2,000 meters using four Legendary answers.
        for _ in range(4):
            self.game.submitAnswer("san marino", 5.0)

        # Reach 2,300 meters.
        self.game.submitAnswer("estonia", 5.0)

        self.assertEqual(
            self.game._player.getElevation(),
            2300
        )

        # A 500-meter reward should only add 200 meters.
        feedback = self.game.submitAnswer("san marino", 5.0)

        self.assertEqual(feedback["meters"], 200)
        self.assertEqual(feedback["elevation"], MOUNTAIN_HEIGHT)
        self.assertTrue(self.game.isSummitReached())
        self.assertTrue(self.game.isGameOver())

    # G14 - Prevent gameplay before an expedition starts.
    def test_submission_before_start(self):
        answerFeedback = self.game.submitAnswer("france", 3.0)
        skipFeedback = self.game.skipQuestion(3.0)

        self.assertFalse(answerFeedback["accepted"])
        self.assertFalse(skipFeedback["skipped"])
        self.assertIsNone(self.game.getCurrentQuestion())
        self.assertEqual(self.game.getQuestionNumber(), 0)
        self.assertEqual(
            self.game._player.getElevation(),
            STARTING_ELEVATION
        )

    # G15 - Reject expeditions with insufficient questions.
    def test_insufficient_questions(self):
        emptyBank = QuestionBank()
        game = Game(emptyBank)

        with self.assertRaises(ValueError):
            game.startGame()

        self.assertIsNone(game.getCurrentQuestion())
        self.assertEqual(game.getQuestionNumber(), 0)


if __name__ == "__main__":
    unittest.main()