# Author: Bianca Butler
# Date: December 18, 2026

from src.game import Game
from src.question import Question
from src.question_bank import QuestionBank
from src.config import MAX_QUESTIONS, MOUNTAIN_HEIGHT
import time

def createQuestionBank() -> QuestionBank:

    # Create a temporary question bank for the command-line prototype.
    questionBank = QuestionBank()

    # Question 1 - Geography
    question1 = Question(
        1,
        "Name a country in Europe.",
        "Geography",
        {
            "france": "Common",
            "germany": "Common",
            "italy": "Common",

            "portugal": "Uncommon",
            "norway": "Uncommon",
            "sweden": "Uncommon",

            "estonia": "Rare",
            "latvia": "Rare",
            "lithuania": "Rare",

            "andorra": "Epic",
            "liechtenstein": "Epic",
            "monaco": "Epic",

            "san marino": "Legendary",
            "vatican city": "Legendary",
            "luxembourg": "Legendary"
        }
    )

    questionBank.addQuestion(question1)

    # Question 2 - Music
    question2 = Question(
        2,
        "Name a musical instrument.",
        "Music",
        {
            "guitar": "Common",
            "piano": "Common",
            "drums": "Common",

            "violin": "Uncommon",
            "flute": "Uncommon",
            "trumpet": "Uncommon",

            "cello": "Rare",
            "clarinet": "Rare",
            "saxophone": "Rare",

            "oboe": "Epic",
            "bassoon": "Epic",
            "mandolin": "Epic",

            "theremin": "Legendary",
            "hurdy-gurdy": "Legendary",
            "otamatone": "Legendary"
        }
    )

    questionBank.addQuestion(question2)

    # Question 3 - Science
    question3 = Question(
        3,
        "Name a chemical element.",
        "Science",
        {
            "oxygen": "Common",
            "hydrogen": "Common",
            "carbon": "Common",

            "gold": "Uncommon",
            "silver": "Uncommon",
            "iron": "Uncommon",

            "neon": "Rare",
            "titanium": "Rare",
            "magnesium": "Rare",

            "tungsten": "Epic",
            "xenon": "Epic",
            "bismuth": "Epic",

            "astatine": "Legendary",
            "oganesson": "Legendary",
            "rutherfordium": "Legendary"
        }
    )

    questionBank.addQuestion(question3)

    # Question 4 - Animals
    question4 = Question(
        4,
        "Name an animal that lives in the ocean.",
        "Animals",
        {
            "shark": "Common",
            "dolphin": "Common",
            "whale": "Common",

            "octopus": "Uncommon",
            "jellyfish": "Uncommon",
            "sea turtle": "Uncommon",

            "stingray": "Rare",
            "seahorse": "Rare",
            "barracuda": "Rare",

            "anglerfish": "Epic",
            "narwhal": "Epic",
            "manta ray": "Epic",

            "goblin shark": "Legendary",
            "vampire squid": "Legendary",
            "dumbo octopus": "Legendary"
        }
    )

    questionBank.addQuestion(question4)

    # Question 5 - Sports
    question5 = Question(
        5,
        "Name an Olympic sport.",
        "Sports",
        {
            "basketball": "Common",
            "swimming": "Common",
            "gymnastics": "Common",

            "tennis": "Uncommon",
            "boxing": "Uncommon",
            "volleyball": "Uncommon",

            "archery": "Rare",
            "fencing": "Rare",
            "rowing": "Rare",

            "badminton": "Epic",
            "taekwondo": "Epic",
            "water polo": "Epic",

            "modern pentathlon": "Legendary",
            "trampoline gymnastics": "Legendary",
            "canoe slalom": "Legendary"
        }
    )

    questionBank.addQuestion(question5)

    # Question 6 - Food
    question6 = Question(
        6,
        "Name a fruit.",
        "Food",
        {
            "apple": "Common",
            "banana": "Common",
            "orange": "Common",

            "strawberry": "Uncommon",
            "grape": "Uncommon",
            "watermelon": "Uncommon",

            "pineapple": "Rare",
            "kiwi": "Rare",
            "mango": "Rare",

            "dragon fruit": "Epic",
            "passion fruit": "Epic",
            "pomegranate": "Epic",

            "rambutan": "Legendary",
            "mangosteen": "Legendary",
            "durian": "Legendary"
        }
    )

    questionBank.addQuestion(question6)

    # Question 7 - Technology
    question7 = Question(
        7,
        "Name a programming language.",
        "Technology",
        {
            "python": "Common",
            "java": "Common",
            "javascript": "Common",

            "c++": "Uncommon",
            "c": "Uncommon",
            "c#": "Uncommon",

            "ruby": "Rare",
            "swift": "Rare",
            "php": "Rare",

            "rust": "Epic",
            "kotlin": "Epic",
            "lua": "Epic",

            "gdscript": "Legendary",
            "haskell": "Legendary",
            "tranquility": "Legendary"
        }
    )

    questionBank.addQuestion(question7)

    # Question 8 - Astronomy
    question8 = Question(
        8,
        "Name a planet in our solar system.",
        "Astronomy",
        {
            "earth": "Common",
            "mars": "Common",

            "jupiter": "Uncommon",
            "saturn": "Uncommon",

            "venus": "Rare",
            "mercury": "Rare",

            "neptune": "Epic",

            "uranus": "Legendary"
        }
    )

    questionBank.addQuestion(question8)

    # Question 9 - Geography
    question9 = Question(
        9,
        "Name a U.S. state.",
        "Geography",
        {
            "california": "Common",
            "texas": "Common",
            "florida": "Common",

            "new york": "Uncommon",
            "pennsylvania": "Uncommon",
            "georgia": "Uncommon",

            "maryland": "Rare",
            "colorado": "Rare",
            "oregon": "Rare",

            "vermont": "Epic",
            "montana": "Epic",
            "rhode island": "Epic",

            "wyoming": "Legendary",
            "north dakota": "Legendary",
            "delaware": "Legendary"
        }
    )

    questionBank.addQuestion(question9)

    # Question 10 - Animals
    question10 = Question(
        10,
        "Name a species of bird.",
        "Animals",
        {
            "bald eagle": "Common",
            "american robin": "Common",
            "house sparrow": "Common",

            "northern cardinal": "Uncommon",
            "blue jay": "Uncommon",
            "barn owl": "Uncommon",

            "peregrine falcon": "Rare",
            "golden eagle": "Rare",
            "snowy owl": "Rare",

            "atlantic puffin": "Epic",
            "shoebill": "Epic",
            "secretarybird": "Epic",

            "kakapo": "Legendary",
            "harpy eagle": "Legendary",
            "philippine eagle": "Legendary"
        }
    )

    questionBank.addQuestion(question10)

    # Return the populated question bank.
    return questionBank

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
    populatedQuestionBank = createQuestionBank()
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