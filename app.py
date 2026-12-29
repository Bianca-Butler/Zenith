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
    game = Game(questionBank)
    game.startGame()
    gameID = str(uuid4())
    activeGames[gameID] = game
    resetQuestionTimer(gameID)
    session["gameID"] = gameID

    return redirect(url_for("playGame"))

@app.route("/game")
def playGame():
    with submissionLock:
        game = getActiveGame()
        gameID = session.get("gameID")

        if game is None:
            return redirect(url_for("home"))

        if not hasQuestionTimer(gameID):
            return redirect(url_for("home"))

        currentQuestion = game.getCurrentQuestion()

        if currentQuestion is None:
            return redirect(url_for("home"))

        timeRemaining = ceil(getRemainingTime(gameID))

        return render_template(
            "game.html",
            questionNumber=game.getQuestionNumber(),
            maxQuestions=MAX_QUESTIONS,
            questionText=currentQuestion.getQuestionText(),
            timeRemaining=timeRemaining,
            elevation=game.getPlayerElevation(),
            mountainHeight=MOUNTAIN_HEIGHT,
            gameID=gameID
        )


@app.route("/submit", methods=["POST"])
def submitAnswer():
    answer = request.form.get("answer", "")

    with submissionLock:
        game = getActiveGame()

        if game is None:
            return redirect(url_for("home"))

        if not hasQuestionTimer(session["gameID"]):
            return redirect(url_for("home"))

        if not isValidSubmission(game):
            return redirect(url_for("playGame"))

        answer = answer.strip()
        elapsedTime = getElapsedTime(session["gameID"])
        responseTime = min(QUESTION_TIME_LIMIT, elapsedTime)

        if elapsedTime >= QUESTION_TIME_LIMIT:
            result = game.skipQuestion(QUESTION_TIME_LIMIT)
        else:
            result = game.submitAnswer(answer, responseTime)

        if game.isGameOver():
            clearQuestionTimer(session["gameID"])
        elif result.get("accepted", False) or result.get("skipped", False):
            resetQuestionTimer(session["gameID"])

    return redirect(url_for("playGame"))


@app.route("/skip", methods=["POST"])
def skipQuestion():
    with submissionLock:
        game = getActiveGame()
        
        if game is None:
            return redirect(url_for("home"))

        if not hasQuestionTimer(session["gameID"]):
            return redirect(url_for("home"))

        if not isValidSubmission(game):
            return redirect(url_for("playGame"))

        responseTime = getResponseTime(session["gameID"])
        result = game.skipQuestion(responseTime)

        if game.isGameOver():
            clearQuestionTimer(session["gameID"])
        elif result["skipped"]:
            resetQuestionTimer(session["gameID"])
    
    return redirect(url_for("playGame"))