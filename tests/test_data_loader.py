import json
import tempfile
import unittest
from pathlib import Path

from src.data_loader import loadQuestions
from src.question_bank import QuestionBank


# Unit tests for JSON question loading and data validation.
class TestDataLoader(unittest.TestCase):

    # Create a temporary directory and sample question before each test.
    def setUp(self):
        self.tempDirectory = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempDirectory.cleanup)

        self.filePath = Path(self.tempDirectory.name) / "questions.json"

        self.validQuestion = {
            "questionID": 1,
            "questionText": "Name a country in Europe.",
            "category": "Geography",
            "acceptedAnswers": {
                "Common": ["france", "germany"],
                "Uncommon": ["portugal"],
                "Rare": ["estonia"],
                "Epic": ["monaco"],
                "Legendary": ["san marino"]
            }
        }

    # Write test data to a temporary JSON file.
    def writeJson(self, data):
        with self.filePath.open("w", encoding="utf-8") as file:
            json.dump(data, file)

    # DL01 - Verify a valid JSON file loads successfully.
    def test_load_valid_questions(self):
        self.writeJson([self.validQuestion])

        bank = loadQuestions(self.filePath)

        self.assertIsInstance(bank, QuestionBank)
        self.assertEqual(bank.getQuestionCount(), 1)

        question = bank.getQuestion(1)

        self.assertIsNotNone(question)
        self.assertEqual(question.getQuestionID(), 1)
        self.assertEqual(
            question.getQuestionText(),
            "Name a country in Europe."
        )
        self.assertEqual(question.getCategory(), "Geography")

    # DL02 - Verify multiple questions preserve their original order.
    def test_load_multiple_questions(self):
        secondQuestion = {
            "questionID": 2,
            "questionText": "Name a fruit.",
            "category": "Food",
            "acceptedAnswers": {
                "Common": ["apple", "banana"]
            }
        }

        self.writeJson([secondQuestion, self.validQuestion])

        bank = loadQuestions(self.filePath)
        questions = bank.getAllQuestions()

        self.assertEqual(bank.getQuestionCount(), 2)
        self.assertEqual(questions[0].getQuestionID(), 2)
        self.assertEqual(questions[1].getQuestionID(), 1)

    # DL03 - Verify grouped answers are converted correctly.
    def test_answer_mapping_conversion(self):
        self.writeJson([self.validQuestion])

        bank = loadQuestions(self.filePath)
        question = bank.getQuestion(1)

        expected = {
            "france": "Common",
            "germany": "Common",
            "portugal": "Uncommon",
            "estonia": "Rare",
            "monaco": "Epic",
            "san marino": "Legendary"
        }

        self.assertEqual(question.getAcceptedAnswers(), expected)

    # DL04 - Verify answers are normalized during loading.
    def test_answer_normalization(self):
        self.validQuestion["acceptedAnswers"] = {
            "Common": ["  FRANCE  ", "Germany", "ITALY"]
        }

        self.writeJson([self.validQuestion])

        bank = loadQuestions(self.filePath)
        question = bank.getQuestion(1)

        expected = {
            "france": "Common",
            "germany": "Common",
            "italy": "Common"
        }

        self.assertEqual(question.getAcceptedAnswers(), expected)

    # DL05 - Reject JSON data that is not a list.
    def test_invalid_json_root(self):
        for value in [{}, "invalid", 123, None, True]:
            with self.subTest(value=value):
                self.writeJson(value)

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL06 - Reject an empty question collection.
    def test_empty_question_collection(self):
        self.writeJson([])

        with self.assertRaises(ValueError):
            loadQuestions(self.filePath)

    # DL07 - Reject questions that are not dictionaries.
    def test_invalid_question_format(self):
        for value in ["invalid", 123, None, [], False]:
            with self.subTest(value=value):
                self.writeJson([value])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL08 - Reject questions missing required properties.
    def test_missing_required_properties(self):
        requiredKeys = [
            "questionID",
            "questionText",
            "category",
            "acceptedAnswers"
        ]

        for key in requiredKeys:
            with self.subTest(missingKey=key):
                question = self.validQuestion.copy()
                del question[key]

                self.writeJson([question])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL09 - Reject invalid question IDs.
    def test_invalid_question_id(self):
        for value in [0, -1, "1", 1.5, None, True, False]:
            with self.subTest(value=value):
                self.validQuestion["questionID"] = value
                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL10 - Reject invalid question text.
    def test_invalid_question_text(self):
        for value in ["", "   ", 123, None, False]:
            with self.subTest(value=value):
                self.validQuestion["questionText"] = value
                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL11 - Reject invalid question categories.
    def test_invalid_category(self):
        for value in ["", "   ", 123, None, False]:
            with self.subTest(value=value):
                self.validQuestion["category"] = value
                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL12 - Reject invalid accepted answer dictionaries.
    def test_invalid_accepted_answers(self):
        for value in [{}, [], "france", 123, None]:
            with self.subTest(value=value):
                self.validQuestion["acceptedAnswers"] = value
                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL13 - Reject unrecognized rarity classifications.
    def test_invalid_rarity(self):
        self.validQuestion["acceptedAnswers"] = {
            "Mythical": ["france"]
        }

        self.writeJson([self.validQuestion])

        with self.assertRaises(ValueError):
            loadQuestions(self.filePath)

    # DL14 - Reject empty or incorrectly formatted answer lists.
    def test_invalid_answer_lists(self):
        for value in [[], "france", {}, 123, None]:
            with self.subTest(value=value):
                self.validQuestion["acceptedAnswers"] = {
                    "Common": value
                }

                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL15 - Reject invalid individual answers.
    def test_invalid_individual_answers(self):
        for value in ["", "   ", 123, None, True, []]:
            with self.subTest(value=value):
                self.validQuestion["acceptedAnswers"] = {
                    "Common": [value]
                }

                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL16 - Reject duplicate answers after normalization.
    def test_duplicate_answers(self):
        testCases = [
            {"Common": ["france", "france"]},
            {"Common": ["France", "FRANCE"]},
            {"Common": ["france", "  france  "]},
            {"Common": ["france"], "Rare": ["France"]}
        ]

        for answers in testCases:
            with self.subTest(answers=answers):
                self.validQuestion["acceptedAnswers"] = answers
                self.writeJson([self.validQuestion])

                with self.assertRaises(ValueError):
                    loadQuestions(self.filePath)

    # DL17 - Reject duplicate question IDs.
    def test_duplicate_question_ids(self):
        secondQuestion = self.validQuestion.copy()
        secondQuestion["questionText"] = "Another question."

        self.writeJson([self.validQuestion, secondQuestion])

        with self.assertRaises(ValueError):
            loadQuestions(self.filePath)

    # DL18 - Verify a missing file raises FileNotFoundError.
    def test_missing_json_file(self):
        with self.assertRaises(FileNotFoundError):
            loadQuestions(self.filePath)

    # DL19 - Verify malformed JSON raises JSONDecodeError.
    def test_malformed_json(self):
        with self.filePath.open("w", encoding="utf-8") as file:
            file.write('{"questionID": 1,')

        with self.assertRaises(json.JSONDecodeError):
            loadQuestions(self.filePath)


if __name__ == "__main__":
    unittest.main()