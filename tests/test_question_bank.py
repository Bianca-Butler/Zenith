
import unittest

from src.question import Question
from src.question_bank import QuestionBank


# Unit tests for the QuestionBank class.
class TestQuestionBank(unittest.TestCase):

    # Initialize a question bank and sample questions before each test.
    def setUp(self):
        self.questionBank = QuestionBank()

        self.question1 = Question(
            1,
            "Name a country in Europe.",
            "Geography",
            {
                "france": "Common",
                "portugal": "Uncommon",
                "estonia": "Rare"
            }
        )

        self.question2 = Question(
            2,
            "Name a musical instrument.",
            "Music",
            {
                "guitar": "Common",
                "violin": "Uncommon",
                "theremin": "Rare"
            }
        )

    # QB01: Verify that the question bank initializes empty.
    def test_empty_question_bank(self):
        self.assertEqual(self.questionBank.getQuestionCount(), 0)
        self.assertEqual(self.questionBank.getAllQuestions(), [])

    # QB02: Verify question addition and defensive copying.
    def test_add_question(self):
        self.questionBank.addQuestion(self.question1)
        self.questionBank.addQuestion(self.question2)

        self.assertEqual(self.questionBank.getQuestionCount(), 2)
        self.assertEqual(
            self.questionBank.getAllQuestions(),
            [self.question1, self.question2]
        )

        # Verify that modifying the returned list does not affect the bank.
        questions = self.questionBank.getAllQuestions()
        questions.clear()

        self.assertEqual(self.questionBank.getQuestionCount(), 2)

    # QB03: Verify retrieval of a question using its unique ID.
    def test_get_question_by_id(self):
        self.questionBank.addQuestion(self.question1)
        self.questionBank.addQuestion(self.question2)

        self.assertIs(
            self.questionBank.getQuestion(1),
            self.question1
        )

        self.assertIs(
            self.questionBank.getQuestion(2),
            self.question2
        )

    # QB04: Verify retrieval of a nonexistent question.
    def test_get_nonexistent_question(self):
        self.assertIsNone(self.questionBank.getQuestion(999))

        self.questionBank.addQuestion(self.question1)

        self.assertIsNone(self.questionBank.getQuestion(999))

    # QB05: Verify that duplicate question IDs are rejected.
    def test_duplicate_question_id(self):
        self.questionBank.addQuestion(self.question1)

        duplicateQuestion = Question(
            1,
            "Name an Olympic sport.",
            "Sports",
            {"swimming": "Common"}
        )

        with self.assertRaises(ValueError):
            self.questionBank.addQuestion(duplicateQuestion)

        # Verify that the original collection remains unchanged.
        self.assertEqual(self.questionBank.getQuestionCount(), 1)
        self.assertIs(
            self.questionBank.getQuestion(1),
            self.question1
        )

    # QB06: Verify selection of ten unique questions in a fixed order.
    def test_get_expedition_questions(self):
        for questionID in range(1, 16):
            question = Question(
                questionID,
                f"Sample question {questionID}",
                "General Knowledge",
                {"answer": "Common"}
            )

            self.questionBank.addQuestion(question)

        selectedQuestions = self.questionBank.getExpeditionQuestions(10)

        selectedIDs = [
            question.getQuestionID()
            for question in selectedQuestions
        ]

        self.assertEqual(len(selectedQuestions), 10)
        self.assertEqual(len(set(selectedIDs)), 10)
        self.assertEqual(selectedIDs, list(range(1, 11)))
        self.assertEqual(self.questionBank.getQuestionCount(), 15)

        # Verify that the selected list is independent of the bank.
        selectedQuestions.clear()

        self.assertEqual(self.questionBank.getQuestionCount(), 15)

        # Verify that all available questions can be selected.
        self.assertEqual(
            len(self.questionBank.getExpeditionQuestions(15)),
            15
        )

    # QB07: Verify that insufficient questions raise an exception.
    def test_insufficient_questions(self):
        self.questionBank.addQuestion(self.question1)
        self.questionBank.addQuestion(self.question2)

        with self.assertRaises(ValueError):
            self.questionBank.getExpeditionQuestions(10)

        # Verify that the original collection remains unchanged.
        self.assertEqual(self.questionBank.getQuestionCount(), 2)

        # Verify that requesting questions from an empty bank fails.
        emptyBank = QuestionBank()

        with self.assertRaises(ValueError):
            emptyBank.getExpeditionQuestions(1)

    # QB08: Verify that zero and negative amounts are rejected.
    def test_invalid_selection_amount(self):
        self.questionBank.addQuestion(self.question1)

        for amount in [0, -1, -5]:
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    self.questionBank.getExpeditionQuestions(amount)

        self.assertEqual(self.questionBank.getQuestionCount(), 1)


if __name__ == "__main__":
    unittest.main()
