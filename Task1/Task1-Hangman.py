#!/usr/bin/env python3
"""Terminal-based Hangman Game."""

import random
import os

HANGMAN_PICS = [
    [
        "  +---+",
        "  |   |",
        "      |",
        "      |",
        "      |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        "      |",
        "      |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        "  |   |",
        "      |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        " /|   |",
        "      |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        "      |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " /    |",
        "      |",
        "========="
    ],
    [
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " / \\  |",
        "      |",
        "========="
    ]
]


def load_word_list(filepath):
    words = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                word = parts[1] if len(parts) >= 2 else line.strip()
                if len(word) >= 4 and word.isalpha():
                    words.append(word.lower())
    except FileNotFoundError:
        print(f"Warning: Word list file not found at {filepath}")
        print("Using built-in word list instead.\n")
        words = [
            "python", "hangman", "developer", "computer", "science",
            "algorithm", "programming", "software", "keyboard", "internet",
            "network", "database", "application", "function", "variable",
            "string", "integer", "boolean", "array", "challenge",
            "solution", "execution", "iteration", "structure"
        ]
    return words


def choose_word(words):
    return random.choice(words)


def display_game_state(word, guessed_letters, wrong_guesses, max_wrong=6):
    print("\n".join(HANGMAN_PICS[wrong_guesses]))
    print()

    display_word = [letter.upper() if letter in guessed_letters else '_' for letter in word]

    print(f"Word: {' '.join(display_word)}")
    print(f"\nGuessed letters: {', '.join(sorted(guessed_letters)) if guessed_letters else 'None'}")
    print(f"Wrong guesses: {wrong_guesses}/{max_wrong}")


def get_guess(guessed_letters):
    while True:
        guess = input("\nGuess a letter: ").strip().lower()

        if len(guess) != 1:
            print("Please enter exactly one letter.")
            continue

        if not guess.isalpha():
            print("Please enter a letter (a-z).")
            continue

        if guess in guessed_letters:
            print(f"You already guessed '{guess}'. Try a different letter.")
            continue

        return guess


def play_hangman():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    wordlist_path = os.path.join(script_dir, "Source_files", "google-10000-english-no-swears.txt")

    if not os.path.exists(wordlist_path):
        wordlist_path = os.path.join(script_dir, "google-10000-english-no-swears.txt")

    words = load_word_list(wordlist_path)

    if not words:
        print("Error: No words available!")
        return

    secret_word = choose_word(words)
    guessed_letters = set()
    wrong_guesses = 0
    max_wrong = 6

    print("=" * 50)
    print("  H A N G M A N")
    print("=" * 50)
    print(f"\nI'm thinking of a {len(secret_word)}-letter word.")
    print("You have 6 incorrect guesses allowed.")

    while wrong_guesses < max_wrong:
        display_game_state(secret_word, guessed_letters, wrong_guesses, max_wrong)

        if all(letter in guessed_letters for letter in secret_word):
            print("\n" + "=" * 50)
            print("  🎉 CONGRATULATIONS! YOU GUESSED THE WORD!")
            print(f"  The word was: {secret_word.upper()}")
            print("=" * 50)
            return

        guess = get_guess(guessed_letters)
        guessed_letters.add(guess)

        if guess in secret_word:
            count = secret_word.count(guess)
            print(f"\n✓ Good guess! The letter '{guess}' appears {count} time(s).")
        else:
            wrong_guesses += 1
            print(f"\n✗ Wrong! The letter '{guess}' is not in the word.")
            if wrong_guesses < max_wrong:
                print(f"You have {max_wrong - wrong_guesses} guesses left.")

    display_game_state(secret_word, guessed_letters, wrong_guesses, max_wrong)
    print("\n" + "=" * 50)
    print("  GAME OVER! YOU'VE BEEN HANGED!")
    print(f"  The word was: {secret_word.upper()}")
    print("=" * 50)


def main():
    while True:
        play_hangman()

        while True:
            choice = input("\nPlay again? (y/n): ").strip().lower()
            if choice in ['y', 'yes']:
                print("\n" + "=" * 50)
                break
            elif choice in ['n', 'no']:
                print("\nThanks for playing Hangman! Goodbye!")
                return
            else:
                print("Please enter 'y' for yes or 'n' for no.")

        if choice in ['n', 'no']:
            break


if __name__ == "__main__":
    main()