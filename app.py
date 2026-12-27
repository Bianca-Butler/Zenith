import os
from uuid import uuid4

from flask import Flask, render_template, session, redirect, url_for

from src.game import Game
from src.data_loader import loadQuestions
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT, QUESTION_TIME_LIMIT

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["ZENITH_SECRET_KEY"]

questionBank = loadQuestions()

if questionBank.getQuestionCount() < MAX_QUESTIONS:
    raise ValueError("Insufficient questions to start an expedition.")

activeGames: dict[str, Game] = {}


def getActiveGame() -> Game | None:
    gameID = session.get("gameID")
    if gameID is None:
        return None

    return activeGames.get(gameID)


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
    session["gameID"] = gameID

    return redirect(url_for("playGame"))


@app.route("/game")
def playGame():
    game = getActiveGame()

    if game is None:
        return redirect(url_for("home"))

    currentQuestion = game.getCurrentQuestion()

    if currentQuestion is None:
        return redirect(url_for("home"))

    return render_template(
        "game.html",
        questionNumber = game.getQuestionNumber(),
        maxQuestions = MAX_QUESTIONS,
        questionText = currentQuestion.getQuestionText(),
        timeRemaining = QUESTION_TIME_LIMIT,
        elevation = game.getPlayerElevation(),
        mountainHeight = MOUNTAIN_HEIGHT
    )