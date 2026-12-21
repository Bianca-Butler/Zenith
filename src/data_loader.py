# Author: Bianca Butler
# Date: December 20, 2026

import json
from pathlib import Path

from src.question import Question
from src.question_bank import QuestionBank
from src.config import RARITY_REWARDS

# Determine the project's root directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Construct the path to the JSON question bank.
QUESTIONS_FILE = PROJECT_ROOT / "data" / "questions.json"


# Load question data from a JSON file into a QuestionBank.
def loadQuestions(filePath: Path = QUESTIONS_FILE) -> QuestionBank:
    with filePath.open("r", encoding="utf-8") as file:
        # Parse the JSON contents into Python data structures.
        questionData = json.load(file)

    # Ensure the JSON file contains a list of questions.
    if not isinstance(questionData, list):
        raise ValueError("Invalid question data. Expected a list of questions.")

    # Ensure the question collection is not empty.
    if not questionData:
        raise ValueError("The question collection cannot be empty.")

    # Define the required properties for each question.
    requiredKeys = {"questionID", "questionText", "category", "acceptedAnswers"}

    # Initialize an empty question bank.
    questionBank = QuestionBank()

    for question in questionData:
        # Ensure each question is stored as a dictionary.
        if not isinstance(question, dict):
            raise ValueError("Invalid question format. Expected a dictionary.")

        # Ensure the question contains all required properties.
        if not requiredKeys.issubset(question.keys()):
            raise ValueError("Question is missing one or more required properties.")

        # Extract individual question properties for validation.
        questionID = question["questionID"]
        questionText = question["questionText"]
        category = question["category"]
        acceptedAnswers = question["acceptedAnswers"]

        # Ensure the question ID is a positive integer.
        if type(questionID) is not int or questionID <= 0:
            raise ValueError("Question ID must be a positive integer.")

        # Ensure the question text is a non-empty string.
        if not isinstance(questionText, str) or not questionText.strip():
            raise ValueError(
                f"Question {questionID}: Question text must be a non-empty string."
            )

        # Ensure the category is a non-empty string.
        if not isinstance(category, str) or not category.strip():
            raise ValueError(
                f"Question {questionID}: Category must be a non-empty string."
            )

        # Ensure accepted answers are stored in a non-empty dictionary.
        if not isinstance(acceptedAnswers, dict) or not acceptedAnswers:
            raise ValueError(
                f"Question {questionID}: Accepted answers must be a non-empty dictionary."
            )

        # Create a dictionary mapping individual answers to their rarities.
        answerMapping: dict[str, str] = {}

        for rarity, answers in acceptedAnswers.items():
            # Ensure the rarity classification exists in the configuration.
            if rarity not in RARITY_REWARDS:
                raise ValueError(
                    f"Question {questionID}: Invalid rarity classification '{rarity}'."
                )

            # Ensure each rarity contains a non-empty list of answers.
            if not isinstance(answers, list) or not answers:
                raise ValueError(
                    f"Question {questionID}: {rarity} must contain a non-empty list of answers."
                )

            for answer in answers:
                # Ensure each accepted answer is a non-empty string.
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError(
                        f"Question {questionID}: Accepted answers must be non-empty strings."
                    )

                # Normalize the answer for consistent validation.
                normAnswer = answer.strip().lower()

                # Prevent duplicate answers within the same question.
                if normAnswer in answerMapping:
                    raise ValueError(
                        f"Duplicate answer '{normAnswer}' in question {questionID}."
                    )

                # Associate the normalized answer with its rarity.
                answerMapping[normAnswer] = rarity

        # Create a Question object using the validated data.
        newQuestion = Question(
            questionID,
            questionText,
            category,
            answerMapping
        )

        # Add the validated question to the question bank.
        questionBank.addQuestion(newQuestion)

    # Return the populated question bank.
    return questionBank