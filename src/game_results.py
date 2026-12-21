# Author: Bianca Butler
# Date: December 19, 2026

from src.config import RARITY_REWARDS

# Records expedition history and calculates gameplay statistics.
class GameResults:

    def __init__(self) -> None:
        self._answerHistory: list[dict] = []

    # Record an accepted answer and its associated gameplay data.
    def recordAnswer(
            self, 
            questionID: int, 
            answer: str, 
            rarity: str, 
            meters: int, 
            responseTime: float
        ) -> None:

        record = {
            "questionID": questionID,
            "answer": answer,
            "rarity": rarity,
            "meters": meters,
            "responseTime": responseTime,
            "skipped": False
        }

        self._answerHistory.append(record)

    # Record a skipped question without awarding elevation.
    def recordSkip(self, questionID: int, responseTime: float) -> None:
        record = {
            "questionID": questionID,
            "answer": None,
            "rarity": None,
            "meters": 0,
            "responseTime": responseTime,
            "skipped": True
        }

        self._answerHistory.append(record)

    # Return a defensive copy of the expedition's answer history.
    def getAnswerHistory(self) -> list[dict]:
        history = []
        for record in self._answerHistory:
            history.append(record.copy())

        return history

    # Return the total number of questions successfully answered.
    def getQuestionsAnswered(self) -> int:
        count = 0
        for record in self._answerHistory:
            if not record["skipped"]:
                count += 1

        return count

    # Return the total number of questions skipped.
    def getQuestionsSkipped(self) -> int:
        return len(self._answerHistory) - self.getQuestionsAnswered()

    # Return the average response time in seconds.
    def getAverageResponseTime(self) -> float:
        if not self._answerHistory:
            return 0.0

        totalTime = 0.0
        for record in self._answerHistory:
            totalTime += record["responseTime"]

        return totalTime / len(self._answerHistory)

    # Return the number of accepted answers for each rarity classification.
    def getRarityBreakdown(self) -> dict[str, int]:
        breakdown = {}
        for rarity in RARITY_REWARDS:
            breakdown[rarity] = 0

        for record in self._answerHistory:
            if not record["skipped"]:
                rarity = record["rarity"]
                breakdown[rarity] += 1

        return breakdown