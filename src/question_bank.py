# Author: Bianca Butler
# Date: December 15, 2026

from src.question import Question

# Manages the collection of available questions and expedition question selection.
class QuestionBank:

    # Initialize an empty collection of Question objects.
    def __init__(self):
        self._questions: list[Question] = []


    # Mutators
    def addQuestion(self, question: Question) -> None:

        # Prevent duplicate question IDs to maintain unique question identifiers.
        for existingQuestion in self._questions:
            questionID = existingQuestion.getQuestionID()

            if questionID == question.getQuestionID():
                raise ValueError(f"Question ID {questionID} already exists.")
                
        self._questions.append(question) # Add a Question object to the question bank.

    # Retrieve a Question object by its unique ID.
    def getQuestion(self, questionID: int) -> Question | None:
        for question in self._questions:
            uniqueID = question.getQuestionID()

            if uniqueID == questionID:
                return question

        return None

    # Return a defensive copy of the question collection.
    def getAllQuestions(self) -> list[Question]:
        return self._questions.copy()

    # Return the total number of available questions.
    def getQuestionCount(self) -> int:
        return len(self._questions)

    # Select a specified number of questions in a fixed order for an expedition.
    def getExpeditionQuestions(self, amount: int) -> list[Question]:

        if amount <= 0: # Ensure the requested amount is positive.
            raise ValueError("Invalid amount.")
        elif amount > self.getQuestionCount(): # Ensure enough questions are available for the expedition.
            raise ValueError("Insufficient questions.")
        else:
            return self._questions[:amount]