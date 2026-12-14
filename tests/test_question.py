import unittest
from src.question import Question


class TestQuestion(unittest.TestCase):

    def setUp(self):
        # Initialize a fresh accepted-answer dictionary before each test.
        self.acceptedAnswers = {
            "france": "Common",
            "germany": "Common",
            "portugal": "Uncommon",
            "estonia": "Rare",
            "andorra": "Epic",
            "san marino": "Legendary"
        }

        # Create a fresh Question object to maintain test isolation.
        self.question = Question(
            1,
            "Name a country in Europe.",
            "Geography",
            self.acceptedAnswers
        )

        # Q01 - Verify that the question's getters return the correct data.
    def test_question_metadata(self):
        self.assertEqual(self.question.getQuestionID(), 1)
        self.assertEqual(
            self.question.getQuestionText(),
            "Name a country in Europe."
        )
        self.assertEqual(self.question.getCategory(), "Geography")
        self.assertEqual(
            self.question.getAcceptedAnswers(),
            self.acceptedAnswers
        )

        # Q02 - Verify that recognized answers are accepted.
    def test_recognized_answers(self):
        self.assertTrue(self.question.isAcceptedAnswer("france"))
        self.assertTrue(self.question.isAcceptedAnswer("germany"))
        self.assertTrue(self.question.isAcceptedAnswer("portugal"))
        self.assertTrue(self.question.isAcceptedAnswer("estonia"))
        self.assertTrue(self.question.isAcceptedAnswer("andorra"))
        self.assertTrue(self.question.isAcceptedAnswer("san marino"))

        # Q03 - Verify that unrecognized answers are rejected.
    def test_unrecognized_answers(self):
        self.assertFalse(self.question.isAcceptedAnswer("canada"))
        self.assertFalse(self.question.isAcceptedAnswer("japan"))
        self.assertFalse(self.question.isAcceptedAnswer("banana"))
        self.assertFalse(self.question.isAcceptedAnswer("frnace"))

        # Q04 - Verify that answer recognition is case-insensitive.
    def test_capitalization(self):
        self.assertTrue(self.question.isAcceptedAnswer("France"))
        self.assertTrue(self.question.isAcceptedAnswer("FRANCE"))
        self.assertTrue(self.question.isAcceptedAnswer("fRaNcE"))
        self.assertTrue(self.question.isAcceptedAnswer("San Marino"))

        self.assertEqual(self.question.getAnswerRarity("ESTONIA"), "Rare")
        self.assertEqual(self.question.getAnswerRarity("Andorra"), "Epic")

        # Q05 - Verify that surrounding whitespace does not affect answer recognition.
    def test_surrounding_whitespace(self):
        self.assertTrue(self.question.isAcceptedAnswer("  france"))
        self.assertTrue(self.question.isAcceptedAnswer("france  "))
        self.assertTrue(self.question.isAcceptedAnswer("  france  "))
        self.assertTrue(self.question.isAcceptedAnswer("  FRANCE  "))
        self.assertTrue(self.question.isAcceptedAnswer("  san marino  "))

        self.assertEqual(self.question.getAnswerRarity("  estonia  "), "Rare")
        self.assertEqual(self.question.getAnswerRarity("\tandorra\n"), "Epic")

        # Q06 - Verify that answers return the correct rarity classification.
    def test_rarity_lookup(self):
        self.assertEqual(self.question.getAnswerRarity("france"), "Common")
        self.assertEqual(self.question.getAnswerRarity("germany"), "Common")
        self.assertEqual(self.question.getAnswerRarity("portugal"), "Uncommon")
        self.assertEqual(self.question.getAnswerRarity("estonia"), "Rare")
        self.assertEqual(self.question.getAnswerRarity("andorra"), "Epic")
        self.assertEqual(self.question.getAnswerRarity("san marino"), "Legendary")

        # Verify that unrecognized answers return None.
        self.assertIsNone(self.question.getAnswerRarity("canada"))
        self.assertIsNone(self.question.getAnswerRarity("banana"))

        # Q07 - Verify that empty and whitespace-only answers are rejected.
    def test_empty_input(self):
        self.assertFalse(self.question.isAcceptedAnswer(""))
        self.assertFalse(self.question.isAcceptedAnswer(" "))
        self.assertFalse(self.question.isAcceptedAnswer("   "))
        self.assertFalse(self.question.isAcceptedAnswer("\t\n"))

        # Verify that empty inputs have no rarity classification.
        self.assertIsNone(self.question.getAnswerRarity(""))
        self.assertIsNone(self.question.getAnswerRarity("   "))
        self.assertIsNone(self.question.getAnswerRarity("\t\n"))

        # Q08 - Verify that defensive copying protects the internal dictionary.
    def test_defensive_copying(self):

        # Test constructor protection.
        self.acceptedAnswers["france"] = "Legendary"
        self.acceptedAnswers["canada"] = "Rare"

        self.assertEqual(self.question.getAnswerRarity("france"), "Common")
        self.assertFalse(self.question.isAcceptedAnswer("canada"))

        # Test getter protection.
        retrievedAnswers = self.question.getAcceptedAnswers()

        retrievedAnswers["estonia"] = "Common"
        retrievedAnswers["japan"] = "Epic"
        del retrievedAnswers["germany"]

        self.assertEqual(self.question.getAnswerRarity("estonia"), "Rare")
        self.assertFalse(self.question.isAcceptedAnswer("japan"))
        self.assertTrue(self.question.isAcceptedAnswer("germany"))

        # Verify that each getter call returns a separate dictionary.
        self.assertIsNot(
            self.question.getAcceptedAnswers(),
            self.question.getAcceptedAnswers()
        )