#!/usr/bin/env python3
"""
Rule-Based Customer Support Chatbot
====================================
A conversational assistant that:
  1. Loads greetings + FAQ knowledge from a JSON dataset.
  2. Normalizes user input (lowercase, strip, punctuation cleanup).
  3. Identifies intents using keyword matching + regular expressions.
  4. Manages conversational state (greeting -> intent -> resolution -> exit).
  5. Falls back gracefully when query confidence is low.

Usage:
    python chatbot.py                     # use default sample_faq.json
    python chatbot.py path/to/faq.json    # use custom dataset
"""

import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

DEFAULT_DATASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_faq.json")

# ---------------------------------------------------------------------------
# Intent definitions: each intent has compiled regex patterns and a response.
# Patterns are matched against normalized (lowercase) user input.
# ---------------------------------------------------------------------------
INTENT_PATTERNS: Dict[str, List[str]] = {
    "hours": [
        r"\b(hours?|timing|timings|open|closing|close|working days?|schedule)\b",
        r"\b(when).*(open|close|work)\b",
        r"\b(operation|business)\s*(hours|times?)\b",
    ],
    "submission": [
        r"\b(submit|submission|upload|hand\s*in|turn\s*in)\b",
        r"\b(github|repo(sitory)?|workspace|project)\b",
        r"\bhow\s+(do|to|can)\s+i\s+(submit|send|upload)\b",
    ],
    "certificate": [
        r"\b(certificate|certification|diploma)\b",
        r"\b(when|how).*(receive|get|issue[d]?)\b.*\b(certificate|cert)\b",
        r"\bcert(ificate)?\s*(status|delay|issued?)\b",
    ],
    "thanks": [
        r"\b(thanks?|thank\s*you|thx|appreciate[ds]?|great|awesome|perfect)\b",
    ],
    "help": [
        r"\b(help|assist|support|options|menu|commands?|what\s+can\s+you\s+do)\b",
    ],
}

# Exit commands
EXIT_PATTERNS = [r"^(bye|exit|quit|goodbye|good\s*bye|see\s*ya|stop)[!.?\s]*$"]

# Fallback responses (rotated so the bot feels less repetitive)
FALLBACK_RESPONSES = [
    "I'm sorry, I didn't quite understand that. Could you rephrase your question?",
    "Hmm, I'm not sure about that one. Try asking about our hours, project submission, or certificates.",
    "That's beyond my knowledge right now. Type 'help' to see what I can answer, or 'bye' to exit.",
]

HELP_TEXT = (
    "I can help you with:\n"
    "  • Business hours      -> 'What are your hours of operation?'\n"
    "  • Project submission  -> 'How do I submit my internship project?'\n"
    "  • Certificates        -> 'When will I receive my certificate?'\n"
    "Type your question, or 'bye' / 'exit' / 'quit' to leave."
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def normalize(text: str) -> str:
    """Lowercase, trim and collapse whitespace; drop stray punctuation."""
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    # Remove characters that are not word chars, spaces or apostrophes
    text = re.sub(r"[^\w\s']", "", text)
    return text


def load_dataset(filepath: str) -> Dict:
    """Load greetings and FAQ entries from a JSON file with error handling."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"[ERROR] Dataset file '{filepath}' not found. Exiting.", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as je:
        print(f"[ERROR] Dataset file '{filepath}' is not valid JSON: {je}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, dict):
        print(f"[ERROR] Dataset root must be a JSON object.", file=sys.stderr)
        sys.exit(1)

    return {
        "greetings": [str(g).lower() for g in data.get("greetings", [])],
        "faqs": [faq for faq in data.get("faqs", []) if isinstance(faq, dict) and faq.get("question")],
    }


def build_faq_matchers(faqs: List[Dict]) -> List[Tuple[re.Pattern, str, str]]:
    """
    Build regex matchers for each FAQ question.
    Each significant word in the question becomes a required-ish keyword token;
    we compile a pattern that matches if at least ~60% of the keywords appear.
    """
    stop_words = {
        "what", "are", "your", "you", "the", "a", "an", "is", "do", "does",
        "how", "i", "my", "when", "will", "of", "to", "for", "and", "in",
    }
    matchers = []
    for faq in faqs:
        question = str(faq.get("question", ""))
        answer = str(faq.get("answer", ""))
        keywords = [
            w for w in re.findall(r"[a-zA-Z']+", question.lower())
            if w not in stop_words and len(w) > 2
        ]
        if not keywords:
            matchers.append((re.compile(r"(?!x)x"), question, answer))  # never matches
            continue
        # Escape each keyword, allow simple plural variants (s?)
        parts = [re.escape(k) + r"s?" for k in keywords]
        required = max(1, int(round(len(parts) * 0.6)))
        # Positive lookaheads: count how many keyword groups appear
        pattern = "".join(
            rf"(?=(?:.*\b{p}\b))" if idx < required else ""
            for idx, p in enumerate(parts)
        )
        matchers.append((re.compile(pattern), question, answer))
    return matchers


class ChatBot:
    """Rule-based chatbot with greeting, FAQ, fallback and exit handling."""

    def __init__(self, dataset_path: str):
        self.dataset = load_dataset(dataset_path)
        self.greetings = self.dataset["greetings"]
        self.faq_matchers = build_faq_matchers(self.dataset["faqs"])
        self.intent_resolvers = {
            name: [re.compile(p) for p in patterns]
            for name, patterns in INTENT_PATTERNS.items()
        }
        self.exit_patterns = [re.compile(p) for p in EXIT_PATTERNS]
        self.fallback_index = 0
        self.turn_count = 0

    # -- intent detection ---------------------------------------------------
    def match_faq(self, normalized_input: str) -> Optional[Tuple[str, str]]:
        """Return (question, answer) for the best-scoring FAQ match."""
        best = None
        best_score = 0
        for regex, question, answer in self.faq_matchers:
            score = self._faq_score(normalized_input, question)
            if score > best_score:
                best_score = score
                best = (question, answer)
        return best if best_score > 0 else None

    @staticmethod
    def _faq_score(normalized_input: str, question: str) -> int:
        """Count how many significant FAQ keywords appear in the user input."""
        stop_words = {"what", "are", "your", "you", "the", "a", "an", "is",
                      "do", "does", "how", "i", "my", "when", "will", "of",
                      "to", "for", "and", "in"}
        keywords = [
            w for w in re.findall(r"[a-zA-Z']+", question.lower())
            if w not in stop_words and len(w) > 2
        ]
        if not keywords:
            return 0
        hits = sum(1 for k in keywords if re.search(rf"\b{re.escape(k)}s?\b", normalized_input))
        return hits if hits >= max(1, round(len(keywords) * 0.6)) else 0

    def match_intent(self, normalized_input: str) -> Optional[str]:
        """Return the first intent whose regex matches the input."""
        for intent, regexes in self.intent_resolvers.items():
            if any(r.search(normalized_input) for r in regexes):
                return intent
        return None

    def is_exit(self, normalized_input: str) -> bool:
        return any(r.search(normalized_input) for r in self.exit_patterns)

    def is_greeting(self, normalized_input: str) -> bool:
        return any(g == normalized_input or re.search(rf"\b{re.escape(g)}\b", normalized_input)
                   for g in self.greetings)

    # -- response generation -------------------------------------------------
    def get_response(self, user_input: str) -> Optional[str]:
        """
        Process one user message and return the bot reply.
        Returns None when the user requested to exit.
        """
        self.turn_count += 1
        normalized = normalize(user_input)

        if not normalized:
            return "It looks like you sent an empty message. How can I help you?"

        # 1. Exit handling
        if self.is_exit(normalized):
            return None

        # 2. Greeting handling (strongest signal, usually first turn)
        if self.is_greeting(normalized):
            return ("Hello! Welcome to Datheon Support. " + HELP_TEXT)

        # 3. Exact intent matching via regex (hours / submission / certificate / thanks / help)
        intent = self.match_intent(normalized)
        if intent == "hours":
            return ("Our hours of operation: Monday through Friday, "
                    "9:00 AM to 6:00 PM IST. We are closed on weekends.")
        if intent == "submission":
            return ("To submit your internship project, push your code to a public GitHub "
                    "repository and paste the repository link into your Student Workspace.")
        if intent == "certificate":
            return ("Certificates are reviewed and issued within 3-5 business days "
                    "after your code review is complete.")
        if intent == "thanks":
            return "You're welcome! Is there anything else I can help you with?"
        if intent == "help":
            return HELP_TEXT

        # 4. FAQ dataset keyword matching (multi-intent / custom questions)
        faq_hit = self.match_faq(normalized)
        if faq_hit:
            question, answer = faq_hit
            return f"{answer}"

        # 5. Fallback for low-confidence queries
        response = FALLBACK_RESPONSES[self.fallback_index % len(FALLBACK_RESPONSES)]
        self.fallback_index += 1
        return response


# ---------------------------------------------------------------------------
# CLI loop
# ---------------------------------------------------------------------------
def run_chatbot(dataset_path: str) -> None:
    bot = ChatBot(dataset_path)

    print("=" * 60)
    print("        DATHEON CUSTOMER SUPPORT ASSISTANT")
    print("=" * 60)
    print("Dataset loaded:", dataset_path)
    print(f"FAQs indexed: {len(bot.faq_matchers)} | Greetings: {len(bot.greetings)}")
    print("-" * 60)
    print("Bot: Hello! I'm your support assistant. Type 'help' to see")
    print("     what I can answer, or 'bye' to exit.")
    print("-" * 60)

    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Session ended unexpectedly. Goodbye!")
            break

        if not user_input.strip():
            print("Bot: Please type a message.")
            continue

        response = bot.get_response(user_input)

        if response is None:
            print("Bot: Thank you for chatting with Datheon Support. Goodbye! 👋")
            break

        print(f"Bot: {response}")

    print("-" * 60)
    print(f"Session summary: {bot.turn_count} message(s) processed.")
    print("=" * 60)


def main():
    dataset = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DATASET
    run_chatbot(dataset)


if __name__ == "__main__":
    main()
