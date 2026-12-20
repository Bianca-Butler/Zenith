# Author: Bianca Butler
# Date: December 18, 2026

from src.game import Game
from src.data_loader import loadQuestions
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT
import time

# Display the game's welcome message and gameplay instructions.
def displayWelcome() -> None:
    print("=" * 35)
    print("Zenith".center(34))
    print("=" * 35)

    print()
    print("Welcome to Zenith!")

    print()
    print("Your objective is to reach the summit")
    print("by answering trivia questions.")

    print()
    print("Expedition Rules: ")
    print(f"- Answer up to {MAX_QUESTIONS} questions.")
    print("- Rarer answers earn more elevation.")
    print(f"- Reach {MOUNTAIN_HEIGHT} meters to win.")
    print("- Type 'skip' to skip a question.")

    print()
    print("Good luck, climber!")
    print("=" * 35)

# Display the outcome of the completed expedition.
def displayResults(game: Game) -> None:
    if game.isSummitReached():
        print("=" * 35)
        print("SUMMIT REACHED!".center(34))
        print("=" * 35)

        print()
        print("Congratulations! You reached the summit.")
    else:
        print("=" * 35)
        print("EXPEDITION COMPLETE".center(34))
        print("=" * 35)

        print()
        print("You ran out of questions before")
        print("reaching the summit.")

    finalElevation = game.getPlayerElevation()
    percentageClimbed = (finalElevation / MOUNTAIN_HEIGHT) * 100

    # Retrieve expedition statistics and rarity breakdown.
    results = game.getResults()
    questionsAnswered = results.getQuestionsAnswered()
    questionsSkipped = results.getQuestionsSkipped()
    averageResponseTime = results.getAverageResponseTime()
    rarityBreakdown = results.getRarityBreakdown()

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
    print("-" * 35)
    for rarity, count in rarityBreakdown.items():
        label = rarity + ":"
        print(f"{label:<14}{count}")
    print("=" * 35)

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
    # Load the question bank from the JSON data file.
    populatedQuestionBank = loadQuestions()
    game = Game(populatedQuestionBank)

    displayWelcome()

    # Allow the player to participate in multiple expeditions.
    while True:
        game.startGame()
        previousQuestionNumber = 0 # Tracks the previously displayed question
        startTime = 0.0 # Stores the question's starting timestamp

        # Continue the expedition until a completion condition is reached.
        while not game.isGameOver():
            currentQuestion = game.getCurrentQuestion()
            currentQuestionNumber = game.getQuestionNumber()

            # Start the response timer only when a new question is displayed.
            if currentQuestionNumber != previousQuestionNumber:
                startTime = time.perf_counter()
                previousQuestionNumber = currentQuestionNumber

            # Display the current question and category.
            print("=" * 35)
            print(f"Question {currentQuestionNumber} of {MAX_QUESTIONS}")
            print(f"Category: {currentQuestion.getCategory()}")
            print("-" * 35)
            print(currentQuestion.getQuestionText())
            print("=" * 35)

            # Collect the player's response.
            answer = input("Enter your answer: ")

            # Calculate the elapsed time since the question was first displayed.
            responseTime = time.perf_counter() - startTime

            # Process a skipped question or submitted answer.
            if answer.strip().lower() == "skip":
                feedback = game.skipQuestion(responseTime)
            else:
                feedback = game.submitAnswer(answer, responseTime)

            # Allow another attempt for unrecognized answers.
            if feedback.get("accepted") is False:
                print(feedback["message"])
                continue

            # Display feedback for skipped questions.
            if feedback.get("skipped") is True:
                print(feedback["message"])
                print(f"Elevation gained: +{feedback['meters']} m")
                print(f"Current elevation: {feedback['elevation']} / {MOUNTAIN_HEIGHT} m")
                continue

            # Display feedback for accepted answers.
            if feedback.get("accepted") is True:
                print(feedback["message"])
                print(f"Rarity: {feedback['rarity']}")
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