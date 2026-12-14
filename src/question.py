# Author: Bianca Butler
# Date: December 14, 2026

# Represents an individual trivia question and its accepted answers.
class Question:

    # Constructor
    # Initialize the question's metadata and accepted-answer dictionary.
    def __init__(self, questionID: int, questionText: str, category: str, acceptedAnswers: dict):
        self._questionID = questionID
        self._questionText = questionText
        self._category = category
        self._acceptedAnswers = acceptedAnswers.copy()

    # Getters - Provide controlled access to question attributes.
    def getQuestionID(self):
        return self._questionID

    def getQuestionText(self):
        return self._questionText

    def getCategory(self):
        return self._category

    def getAcceptedAnswers(self):
        # Return a defensive copy to protect the internal dictionary from unintended external modifications.
        return self._acceptedAnswers.copy()

    # Answer Normalization
    # Normalize player input to ensure consistent answer comparisons.
    def _normalizeAnswer(self, answer: str) -> str:
        return answer.strip().lower() # Remove surrounding whitespace and convert the answer to lowercase.

    # Answer Validation
    # Determine whether the player's answer exists in the accepted-answer dictionary.
    def isAcceptedAnswer(self, answer: str) -> bool:
        normAnswer = self._normalizeAnswer(answer)
        return normAnswer in self._acceptedAnswers # Return True if the normalized answer exists; otherwise, return False.

    # Rarity Lookup
    
    def getAnswerRarity(self, answer: str) -> str | None:
        normAnswer = self._normalizeAnswer(answer)
        return self._acceptedAnswers.get(normAnswer) # Use get() to return None for unrecognized answers instead of raising a KeyError.