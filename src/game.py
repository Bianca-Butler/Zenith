# Author: Bianca Butler
# Date: December 16, 2026

from src.player import Player
from src.question import Question
from src.question_bank import QuestionBank
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, RARITY_REWARDS

# Coordinates gameplay and manages the state of an expedition.
class Game:

    def __init__(self, questionBank: QuestionBank):
        self._questionBank = questionBank # Store a reference to the supplied question bank.
        self._player = Player() # Create a new Player object for the expedition.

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
        currentQuestion: Question = self.getCurrentQuestion()
        if currentQuestion is None: # Prevent submissions when no active question exists.
            return {"accepted": False, "message": "No active question."}

        # Allow another attempt when the submitted answer is unrecognized.
        if not currentQuestion.isAcceptedAnswer(answer): 
            return {"accepted": False, "message": "Answer not recognized. Try again."}

        # Retrieve the rarity classification of the accepted answer.
        rarity: str = currentQuestion.getAnswerRarity(answer)

        # Determine the corresponding elevation reward in meters.
        meters = RARITY_REWARDS[rarity]

        # Store the player's elevation before applying the reward.
        previousElevation: int = self._player.getElevation()

        # Increase player elevation while respecting the summit cap.
        self._player.increaseElevation(meters, self._mountainHeight)
        updatedElevation: int = self._player.getElevation()

        # Calculate the actual elevation gained after applying the summit cap.
        actualGain: int = updatedElevation - previousElevation

        # Return successful submission feedback for the user interface.
        return {
            "accepted": True,
            "message": "Answer accepted.",
            "rarity": rarity,
            "meters": actualGain,
            "elevation": updatedElevation
        }