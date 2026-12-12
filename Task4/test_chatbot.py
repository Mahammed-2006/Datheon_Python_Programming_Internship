#!/usr/bin/env python3
"""
Unit tests for chatbot.py - rule-based customer support assistant.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import ChatBot, normalize, load_dataset, DEFAULT_DATASET


class TestNormalization(unittest.TestCase):

    def test_normalize_lowercase_and_strip(self):
        self.assertEqual(normalize("  HELLO World  "), "hello world")

    def test_normalize_removes_punctuation(self):
        self.assertEqual(normalize("What are your hours?"), "what are your hours")
        self.assertEqual(normalize("bye!!!"), "bye")

    def test_normalize_collapses_whitespace(self):
        self.assertEqual(normalize("hello    there"), "hello there")


class TestChatBotIntents(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.bot = ChatBot(DEFAULT_DATASET)

    def test_greeting(self):
        self.assertIn("Welcome", self.bot.get_response("hello"))
        self.assertIn("Welcome", self.bot.get_response("HEY!"))
        self.assertIn("Welcome", self.bot.get_response("good morning"))

    def test_hours_intent(self):
        resp = self.bot.get_response("What are your hours of operation?")
        self.assertIn("9:00 AM", resp)
        resp = self.bot.get_response("when do you close?")
        self.assertIn("9:00 AM", resp)

    def test_submission_intent(self):
        resp = self.bot.get_response("How do I submit my internship project?")
        self.assertIn("GitHub", resp)
        resp = self.bot.get_response("where to upload my repo?")
        self.assertIn("GitHub", resp)

    def test_certificate_intent(self):
        resp = self.bot.get_response("When will I receive my certificate?")
        self.assertIn("3-5 business days", resp)

    def test_thanks_intent(self):
        self.assertIn("welcome", self.bot.get_response("thanks"))

    def test_help_intent(self):
        self.assertIn("Business hours", self.bot.get_response("help"))

    def test_fallback(self):
        resp = self.bot.get_response("what is the capital of france")
        self.assertIn("didn't quite understand", resp)

    def test_empty_input(self):
        self.assertIn("empty", self.bot.get_response("   "))

    def test_exit(self):
        for cmd in ("bye", "exit", "quit", "GOODBYE!"):
            self.assertIsNone(self.bot.get_response(cmd))

    def test_multi_intent_keywords(self):
        # 'certificate' + 'receive' matches even without full phrasing
        resp = self.bot.get_response("certificate status?")
        self.assertIn("3-5 business days", resp)

    def test_conversation_flow(self):
        """Simulate a full conversation: greeting -> intent -> resolution -> exit."""
        r1 = self.bot.get_response("hello")
        self.assertIn("Welcome", r1)
        r2 = self.bot.get_response("what are your working hours?")
        self.assertIn("Monday through Friday", r2)
        r3 = self.bot.get_response("thanks")
        self.assertIn("welcome", r3.lower())
        r4 = self.bot.get_response("bye")
        self.assertIsNone(r4)


class TestDatasetLoading(unittest.TestCase):

    def test_load_dataset_valid(self):
        data = load_dataset(DEFAULT_DATASET)
        self.assertIn("greetings", data)
        self.assertIn("faqs", data)
        self.assertGreater(len(data["faqs"]), 0)

    def test_load_dataset_missing_file(self):
        with self.assertRaises(SystemExit):
            load_dataset("nonexistent_file_xyz.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
