# Author: Bianca Butler
# Date: December 16, 2026

from src.player import Player
from src.question import Question
from src.question_bank import QuestionBank
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, RARITY_REWARDS
from src.game_results import GameResults

# Coordinates gameplay and manages the state of an expedition.
class Game:

    def __init__(self, questionBank: QuestionBank) -> None:
        self._questionBank = questionBank # Store a reference to the supplied question bank.
        self._player = Player() # Create a new Player object for the expedition.
        self._results = GameResults() # Create a new GameResults object to track expedition statistics.

        # Initialize the expedition's question collection and current index.
        self._questions: list[Question] = [] 
        self._currentQuestionIndex = 0

        # Initialize expedition settings using the configuration constants.
        self._mountainHeight = MOUNTAIN_HEIGHT
        self._maxQuestions = MAX_QUESTIONS

        # Track whether the expedition has ended.
        self._isFinished = False

    # Initialize or restart an expedition by resetting the game state.
    def startGame(self) -> None:
        self._questions = self._questionBank.getExpeditionQuestions(self._maxQuestions)
        self._player.resetElevation()
        self._results = GameResults() # Reset expedition statistics and answer history.
        self._currentQuestionIndex = 0
        self._isFinished = False

    # Retrieve the current Question object if an active question exists.
    def getCurrentQuestion(self) -> Question | None:
        if (
            self._isFinished 
            or self._currentQuestionIndex < 0 
            or self._currentQuestionIndex >= len(self._questions)
        ):
            return None

        return self._questions[self._currentQuestionIndex]

    # Return the current question number for display to the player.
    def getQuestionNumber(self) -> int:
        if self.getCurrentQuestion() is None:
            return 0
        
        return self._currentQuestionIndex + 1

    # Process a submitted answer and return gameplay feedback.
    def submitAnswer(self, answer: str, responseTime: float) -> dict:
        currentQuestion: Question | None = self.getCurrentQuestion()
        if currentQuestion is None: # Prevent submissions when no active question exists.
            return {"accepted": False, "message": "No active question."}

        # Retrieve the answer's rarity classification if recognized.
        rarity: str | None = currentQuestion.getAnswerRarity(answer)

        # Allow another attempt when the submitted answer is unrecognized.
        if rarity is None: 
            return {"accepted": False, "message": "Answer not recognized. Try again."}

        # Determine the corresponding elevation reward in meters.
        meters: int = RARITY_REWARDS[rarity]

        # Store the player's elevation before applying the reward.
        previousElevation: int = self._player.getElevation()

        # Increase player elevation while respecting the summit cap.
        self._player.increaseElevation(meters, self._mountainHeight)
        updatedElevation: int = self._player.getElevation()

        # Calculate the actual elevation gained after applying the summit cap.
        actualGain: int = updatedElevation - previousElevation

        # Record the accepted answer and its associated expedition data.
        self._results.recordAnswer(
            currentQuestion.getQuestionID(), 
            answer, 
            rarity, 
            actualGain, 
            responseTime
        )

        # Advance after an accepted answer.
        self._nextQuestion()

        # Return successful submission feedback for the user interface.
        return {
            "accepted": True,
            "message": "Answer accepted.",
            "rarity": rarity,
            "meters": actualGain,
            "elevation": updatedElevation
        }

    # Skip the current question without awarding elevation.
    def skipQuestion(self, responseTime: float) -> dict:
        currentQuestion: Question | None = self.getCurrentQuestion()

        if currentQuestion is None:
            return {"skipped": False, "message": "No active question."}

        # Record the skipped question and response time.
        self._results.recordSkip(currentQuestion.getQuestionID(), responseTime)

        # Advance without awarding elevation.
        self._nextQuestion()

        # Return skip feedback while preserving the player's current elevation.
        return {
            "skipped": True,
            "message": "Question skipped.",
            "rarity": None,
            "meters": 0,
            "elevation": self._player.getElevation()
        }

    # Advance the expedition to the next question.
    def _nextQuestion(self) -> None:
        self._currentQuestionIndex += 1
        if self.isGameOver(): # End the expedition if a completion condition has been reached.
            self._endGame()

    # Determine whether the player has reached the mountain's summit.
    def isSummitReached(self) -> bool:
        return self._player.getElevation() >= self._mountainHeight

    # Determine whether the expedition has reached a completion condition.
    def isGameOver(self) -> bool:
        return self.isSummitReached() or self._currentQuestionIndex >= self._maxQuestions

    # Mark the expedition as finished to prevent further gameplay.
    def _endGame(self) -> None:
        self._isFinished = True

    # Return the player's current elevation.
    def getPlayerElevation(self) -> int:
        return self._player.getElevation()

    # Return the current expedition's results.
    def getResults(self) -> GameResults:
        return self._results