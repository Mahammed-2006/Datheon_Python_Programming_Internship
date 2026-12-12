#!/usr/bin/env python3
"""
Datheon Internship — Task Launcher
A Python-based menu system to run all 4 intership tasks from one location.
Displays a numbered list of tasks and launches the corresponding script.
"""

import os
import sys
import subprocess
import platform

# Base directory — parent of Task1/Task2/Task3/Task4
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Task definitions: name, script path relative to BASE_DIR, demo image (for display)
TASKS = [
    {
        "number": 1,
        "name": "Task 1: Hangman Game",
        "script": os.path.join(BASE_DIR, "Task1", "Task1-Hangman.py"),
        "description": "Python word guessing game — select a word, guess letters, avoid hanging!",
        "enabled": os.path.exists(os.path.join(BASE_DIR, "Task1", "Task1-Hangman.py"))
    },
    {
        "number": 2,
        "name": "Task 2: Portfolio Tracker",
        "script": os.path.join(BASE_DIR, "Task2", "portfolio.py"),
        "description": "Investment portfolio tracker — loads CSV stock data, displays info, manages positions.",
        "enabled": os.path.exists(os.path.join(BASE_DIR, "Task2", "portfolio.py"))
    },
    {
        "number": 3,
        "name": "Task 3: Directory Organizer",
        "script": os.path.join(BASE_DIR, "task3", "organizer.py"),
        "description": "Autonomous directory organizer — categorizes files by extension into folders.",
        "enabled": os.path.exists(os.path.join(BASE_DIR, "task3", "organizer.py"))
    },
    {
        "number": 4,
        "name": "Task 4: Support Chatbot",
        "script": os.path.join(BASE_DIR, "task4", "chatbot.py"),
        "description": "Rule-based conversational assistant — answers FAQs about business hours, projects, certificates.",
        "enabled": os.path.exists(os.path.join(BASE_DIR, "task4", "chatbot.py"))
    }
]


def clear_screen():
    """Clear terminal screen based on OS."""
    os.system('cls' if platform.system() == 'Windows' else 'clear')


def print_header():
    """Print the program header."""
    print("=" * 60)
    print("      DATHEON INTERNSHIP — TASK LAUNCHER")
    print("=" * 60)
    print(f"Running on: {platform.system()} {platform.release()}")
    print(f"Base directory: {BASE_DIR}")
    print()


def print_task_menu():
    """Print the task selection menu."""
    print("Select a task to run:")
    print("-" * 60)
    for task in TASKS:
        status = "✅ Available" if task["enabled"] else "❌ Missing"
        print(f"  [{task['number']}] {task['name']:30s} {status}")
    print("  [0] Exit")
    print("-" * 60)


def run_task(task_num: int):
    """Run the selected task script."""
    task = next((t for t in TASKS if t["number"] == task_num), None)
    if not task:
        print(f"❌ Invalid task number: {task_num}")
        return

    if not task["enabled"]:
        print(f"❌ Script not found: {task['script']}")
        print("   Please check the file path and try again.")
        return

    script_path = task["script"]
    print(f"\n▶️  Running: {task['name']}")
    print(f"   Script: {script_path}")
    print("-" * 60)

    try:
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=os.path.dirname(script_path),
            timeout=120  # 2-minute timeout per task
        )
        print(f"✅ Task completed with exit code: {result.returncode}")
    except subprocess.TimeoutExpired:
        print("⏱️  Task timed out after 120 seconds.")
    except FileNotFoundError:
        print(f"❌ Python interpreter not found or script missing: {script_path}")
    except Exception as e:
        print(f"❌ Error running task: {e}")

    print("\n" + "=" * 60)
    input("Press Enter to return to the menu...")
    return


def main():
    """Main launcher loop."""
    while True:
        clear_screen()
        print_header()
        print_task_menu()

        choice = input("\nEnter your choice: ").strip()

        if not choice.isdigit():
            print("❌ Please enter a valid number (0-4).")
            input("Press Enter to continue...")
            continue

        choice = int(choice)

        if choice == 0:
            print("\n👋  Goodbye! Thanks for using the Datheon Task Launcher.")
            break

        if 1 <= choice <= 4:
            run_task(choice)
        else:
            print("❌ Choice out of range. Please select 0-4.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
