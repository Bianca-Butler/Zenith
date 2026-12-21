import unittest
from unittest.mock import patch

from src.main import main
from src.question_bank import QuestionBank


# Verify application-level exception handling.
class TestMain(unittest.TestCase):

    # EH01 - Verify a missing JSON file is handled gracefully.
    def test_missing_question_file(self):
        with (
            patch("src.main.loadQuestions", side_effect=FileNotFoundError),
            patch("builtins.print") as mockPrint,
            patch("src.main.Game") as mockGame
        ):
            main()

            mockPrint.assert_called_once_with(
                "Error: The question data file could not be found."
            )
            mockGame.assert_not_called()

    # EH02 - Verify invalid question data is handled gracefully.
    def test_invalid_question_data(self):
        with (
            patch(
                "src.main.loadQuestions",
                side_effect=ValueError("Invalid question format.")
            ),
            patch("builtins.print") as mockPrint,
            patch("src.main.Game") as mockGame
        ):
            main()

            mockPrint.assert_called_once_with(
                "Error loading question data: Invalid question format."
            )
            mockGame.assert_not_called()

    # EH03 - Verify inaccessible files are handled gracefully.
    def test_inaccessible_question_file(self):
        with (
            patch(
                "src.main.loadQuestions",
                side_effect=PermissionError("Access denied.")
            ),
            patch("builtins.print") as mockPrint,
            patch("src.main.Game") as mockGame
        ):
            main()

            mockPrint.assert_called_once_with(
                "Error accessing the question data file: Access denied."
            )
            mockGame.assert_not_called()

    # EH04 - Verify an insufficient question bank prevents gameplay.
    def test_insufficient_questions(self):
        emptyQuestionBank = QuestionBank()

        with (
            patch("src.main.loadQuestions", return_value=emptyQuestionBank),
            patch("builtins.print") as mockPrint,
            patch("src.main.Game") as mockGame
        ):
            main()

            mockPrint.assert_called_once_with(
                "Error loading question data: "
                "Insufficient questions to start an expedition."
            )
            mockGame.assert_not_called()


if __name__ == "__main__":
    unittest.main()