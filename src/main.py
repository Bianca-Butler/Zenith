# Author: Bianca Butler
# Date: December 18, 2026

import time

from src.game import Game
from src.data_loader import loadQuestions
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT

# Define the width of the command-line interface borders.
DISPLAY_WIDTH = 35


# Display the game's welcome message and gameplay instructions.
def displayWelcome() -> None:
    print("=" * DISPLAY_WIDTH)
    print("Zenith".center(DISPLAY_WIDTH))
    print("=" * DISPLAY_WIDTH)

    print()
    print("Welcome to Zenith!")

    print()
    print("Your objective is to reach the summit")
    print("by answering trivia questions.")

    print()
    print("Expedition Rules:")
    print(f"- Answer up to {MAX_QUESTIONS} questions.")
    print("- Rarer answers earn more elevation.")
    print(f"- Reach {MOUNTAIN_HEIGHT} meters to win.")
    print("- Type 'skip' to skip a question.")

    print()
    print("Good luck, climber!")
    print("=" * DISPLAY_WIDTH)


# Display the outcome and statistics of the completed expedition.
def displayResults(game: Game) -> None:
    if game.isSummitReached():
        print("=" * DISPLAY_WIDTH)
        print("SUMMIT REACHED!".center(DISPLAY_WIDTH))
        print("=" * DISPLAY_WIDTH)

        print()
        print("Congratulations! You reached the summit.")
    else:
        print("=" * DISPLAY_WIDTH)
        print("EXPEDITION COMPLETE".center(DISPLAY_WIDTH))
        print("=" * DISPLAY_WIDTH)

        print()
        print("You ran out of questions before")
        print("reaching the summit.")

    # Calculate final elevation and percentage of the mountain climbed.
    finalElevation = game.getPlayerElevation()
    percentageClimbed = (finalElevation / MOUNTAIN_HEIGHT) * 100

    # Retrieve expedition statistics and rarity breakdown.
    results = game.getResults()
    questionsAnswered = results.getQuestionsAnswered()
    questionsSkipped = results.getQuestionsSkipped()
    averageResponseTime = results.getAverageResponseTime()
    rarityBreakdown = results.getRarityBreakdown()

    # Display final elevation and mountain progress.
    print()
    print(f"Final elevation: {finalElevation} / {MOUNTAIN_HEIGHT} m")
    print(f"Mountain climbed: {percentageClimbed:.2f}%")

    # Display expedition performance statistics.
    print()
    print(f"Questions answered: {questionsAnswered}")
    print(f"Questions skipped: {questionsSkipped}")
    print(f"Average response time: {averageResponseTime:.2f} seconds")

    # Display the number of accepted answers for each rarity.
    print()
    print("Rarity Breakdown")
    print("-" * DISPLAY_WIDTH)

    for rarity, count in rarityBreakdown.items():
        label = rarity + ":"
        print(f"{label:<14}{count}")

    print("=" * DISPLAY_WIDTH)


# Prompt the player to start another expedition.
def playAgain() -> bool:
    while True:
        response = input("Would you like to play again? (yes/no): ").strip().lower()

        if response in ("yes", "y"):
            return True
        elif response in ("no", "n"):
            return False
        else:
            print("Invalid response. Try again.")


# Initialize and run the command-line prototype.
def main() -> None:
    # Load and validate the question bank.
    try:
        populatedQuestionBank = loadQuestions()

        # Ensure enough questions are available for an expedition.
        if populatedQuestionBank.getQuestionCount() < MAX_QUESTIONS:
            raise ValueError("Insufficient questions to start an expedition.")

    except FileNotFoundError:
        print("Error: The question data file could not be found.")
        return

    except ValueError as error:
        print(f"Error loading question data: {error}")
        return

    except OSError as error:
        print(f"Error accessing the question data file: {error}")
        return

    # Initialize the game controller with the populated question bank.
    game = Game(populatedQuestionBank)

    displayWelcome()

    # Allow the player to participate in multiple expeditions.
    while True:
        game.startGame()

        # Initialize response time tracking for the new expedition.
        previousQuestionNumber = 0
        startTime = 0.0

        # Continue the expedition until a completion condition is reached.
        while not game.isGameOver():
            currentQuestion = game.getCurrentQuestion()
            currentQuestionNumber = game.getQuestionNumber()

            # Start the response timer only when a new question is displayed.
            if currentQuestionNumber != previousQuestionNumber:
                startTime = time.perf_counter()
                previousQuestionNumber = currentQuestionNumber

            # Display the current question and category.
            print("=" * DISPLAY_WIDTH)
            print(f"Question {currentQuestionNumber} of {MAX_QUESTIONS}")
            print(f"Category: {currentQuestion.getCategory()}")
            print("-" * DISPLAY_WIDTH)
            print(currentQuestion.getQuestionText())
            print("=" * DISPLAY_WIDTH)

            # Collect the player's response.
            answer = input("Enter your answer: ")

            # Calculate elapsed time since the question was first displayed.
            responseTime = time.perf_counter() - startTime

            # Process a skipped question or submitted answer.
            if answer.strip().lower() == "skip":
                feedback = game.skipQuestion(responseTime)
            else:
                feedback = game.submitAnswer(answer, responseTime)

            # Display the outcome of the player's response.
            print(feedback["message"])

            # Allow another attempt for unrecognized answers or failed skips.
            if (
                feedback.get("accepted") is False
                or feedback.get("skipped") is False
            ):
                continue

            # Display the rarity classification for accepted answers.
            if feedback.get("accepted") is True:
                print(f"Rarity: {feedback['rarity']}")

            # Display elevation progress for accepted and skipped questions.
            print(f"Elevation gained: +{feedback['meters']} m")
            print(f"Current elevation: {feedback['elevation']} / {MOUNTAIN_HEIGHT} m")

        # Display the results of the completed expedition.
        displayResults(game)

        # Exit the program if the player declines another expedition.
        if not playAgain():
            break


# Run the program when this module is executed directly.
if __name__ == "__main__":
    main()