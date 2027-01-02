# Author: Bianca Butler
# Date: December 28, 2026

import os
from uuid import uuid4
from threading import Lock
from time import monotonic
from math import ceil

from flask import Flask, render_template, session, redirect, url_for, request

from src.game import Game
from src.data_loader import loadQuestions
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, QUESTION_TIME_LIMIT

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["ZENITH_SECRET_KEY"]

questionBank = loadQuestions()

if questionBank.getQuestionCount() < MAX_QUESTIONS:
    raise ValueError("Insufficient questions to start an expedition.")

activeGames: dict[str, Game] = {}
questionStartTimes: dict[str, float] = {}
gameFeedback: dict[str, dict] = {}
submissionLock = Lock()


def getActiveGame() -> Game | None:
    gameID = session.get("gameID")
    if gameID is None:
        return None

    return activeGames.get(gameID)


def isValidSubmission(game: Game) -> bool:
    submittedGameID = request.form.get("gameID")
    submittedQuestionNumber = request.form.get("questionNumber", type=int)

    if game.getCurrentQuestion() is None:
        return False

    if (
        submittedGameID != session.get("gameID")
        or submittedQuestionNumber != game.getQuestionNumber()
    ):
        return False

    return True


def resetQuestionTimer(gameID: str) -> None:
    questionStartTimes[gameID] = monotonic()


def clearQuestionTimer(gameID: str) -> None:
    questionStartTimes.pop(gameID, None)


def getElapsedTime(gameID: str) -> float:
    elapsedTime = monotonic() - questionStartTimes[gameID]
    return elapsedTime


def getRemainingTime(gameID: str) -> float:
    remainingTime = QUESTION_TIME_LIMIT - getElapsedTime(gameID)
    return max(0, remainingTime)


def getResponseTime(gameID: str) -> float:
    return min(QUESTION_TIME_LIMIT, getElapsedTime(gameID))


def hasQuestionTimer(gameID: str) -> bool:
    return gameID in questionStartTimes


def setGameFeedback(gameID: str, feedback: dict) -> None:
    gameFeedback[gameID] = feedback


def getGameFeedback(gameID: str) -> dict:
    return gameFeedback.get(gameID, {})


def clearGameFeedback(gameID: str) -> None:
    gameFeedback.pop(gameID, None)


@app.route("/")
def home():
    return render_template(
        "index.html",
        maxQuestions = MAX_QUESTIONS,
        questionTimeLimit = QUESTION_TIME_LIMIT,
        mountainHeight = MOUNTAIN_HEIGHT
    )


@app.route("/start", methods=["POST"])
def startExpedition():
    with submissionLock:
        previousGameID = session.get("gameID")

        if previousGameID is not None:
            clearGameFeedback(previousGameID)
            clearQuestionTimer(previousGameID)
            activeGames.pop(previousGameID, None)

        game = Game(questionBank)
        game.startGame()
        gameID = str(uuid4())

        activeGames[gameID] = game
        resetQuestionTimer(gameID)
        session["gameID"] = gameID

    return redirect(url_for("playGame"))


@app.after_request
def preventStaleGameplay(response):
    if request.endpoint in ("playGame", "expeditionResults"):
        response.cache_control.no_store = True
    return response


@app.route("/game")
def playGame():
    with submissionLock:
        game = getActiveGame()
        if game is None:
            return redirect(url_for("home"))

        gameID = session["gameID"]
        feedback = getGameFeedback(gameID)
        pending = feedback.get("pending", False)
        if pending:
            questionNumber = feedback["questionNumber"]
            questionText = feedback["questionText"]
            remaining = 0
        else:
            if game.isGameOver():
                return redirect(url_for("expeditionResults"))
            question = game.getCurrentQuestion()
            if question is None or not hasQuestionTimer(gameID):
                return redirect(url_for("home"))
            questionNumber = game.getQuestionNumber()
            questionText = question.getQuestionText()
            remaining = getRemainingTime(gameID)

        return render_template(
            "game.html",
            questionNumber=questionNumber,
            maxQuestions=MAX_QUESTIONS,
            questionText=questionText,
            timeRemaining=ceil(remaining),
            remainingSeconds=remaining,
            elevation=game.getPlayerElevation(),
            mountainHeight=MOUNTAIN_HEIGHT,
            gameID=gameID,
            pending=pending,
            finished=game.isGameOver(),
            previousElevation=feedback.get("previousElevation"),
            message=feedback.get("message"),
            accepted=feedback.get("accepted", False),
            answer=feedback.get("answer"),
            rarity=feedback.get("rarity"),
            meters=feedback.get("meters", 0)
        )


@app.post("/abandon")
def abandonExpedition():
    with submissionLock:
        game = getActiveGame()
        if game is None:
            return redirect(url_for("home"))

        gameID = session["gameID"]
        if request.form.get("gameID") != gameID or game.isGameOver():
            return redirect(url_for("playGame"))

        clearGameFeedback(gameID)
        clearQuestionTimer(gameID)
        activeGames.pop(gameID)
        session.pop("gameID")

    return redirect(url_for("home"))


@app.post("/submit")
def submitAnswer():
    return processResponse(request.form.get("answer", "").strip())


@app.post("/skip")
def skipQuestion():
    return processResponse(None)


def processResponse(answer: str | None):
    with submissionLock:
        game = getActiveGame()
        if game is None:
            return redirect(url_for("home"))

        gameID = session["gameID"]
        if getGameFeedback(gameID).get("pending"):
            return redirect(url_for("playGame"))
        if game.isGameOver():
            return redirect(url_for("expeditionResults"))
        if not hasQuestionTimer(gameID):
            return redirect(url_for("home"))
        if not isValidSubmission(game):
            return redirect(url_for("playGame"))

        # Game advances internally, so capture the display before scoring.
        number = game.getQuestionNumber()
        text = game.getCurrentQuestion().getQuestionText()
        previousElevation = game.getPlayerElevation()
        responseTime = getResponseTime(gameID)
        expired = responseTime >= QUESTION_TIME_LIMIT
        if expired or answer is None:
            result = game.skipQuestion(responseTime)
            if expired:
                result["message"] = "Time's up!"
        else:
            result = game.submitAnswer(answer, responseTime)
            if result["accepted"]:
                result["answer"] = answer

        if result.get("accepted") or result.get("skipped"):
            clearQuestionTimer(gameID)
            result.update(
                pending=True,
                questionNumber=number,
                questionText=text,
                previousElevation=previousElevation,
                expired=expired
            )
        setGameFeedback(gameID, result)
    return redirect(url_for("playGame"))


@app.post("/next")
def nextQuestion():
    with submissionLock:
        game = getActiveGame()
        if game is None:
            return redirect(url_for("home"))

        gameID = session["gameID"]
        feedback = getGameFeedback(gameID)
        if (
            not feedback.get("pending")
            or request.form.get("gameID") != gameID
            or request.form.get("questionNumber", type=int) != feedback["questionNumber"]
        ):
            return redirect(url_for("playGame"))

        if game.isGameOver():
            feedback["pending"] = False
            return redirect(url_for("expeditionResults"))

        clearGameFeedback(gameID)
        resetQuestionTimer(gameID)
    return redirect(url_for("playGame"))


@app.route("/results")
def expeditionResults():
    with submissionLock:
        game = getActiveGame()

        if game is None:
            return redirect(url_for("home"))

        if not game.isGameOver() or getGameFeedback(session["gameID"]).get("pending"):
            return redirect(url_for("playGame"))

        result = game.getResults()
        feedback = getGameFeedback(session["gameID"])

        return render_template(
            "results.html",
            summitReached=game.isSummitReached(),
            elevation=game.getPlayerElevation(),
            mountainHeight=MOUNTAIN_HEIGHT,
            questionsAnswered=result.getQuestionsAnswered(),
            questionsUnanswered=result.getQuestionsSkipped(),
            averageResponseTime=round(result.getAverageResponseTime(), 2),
            rarityCounts=result.getRarityBreakdown(),
            message = feedback.get("message", None),
            accepted = feedback.get("accepted", False),
            answer = feedback.get("answer", None),
            rarity = feedback.get("rarity", None),
            meters = feedback.get("meters", 0)
        )