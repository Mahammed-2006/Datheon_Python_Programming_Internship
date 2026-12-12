#!/usr/bin/env python3
"""
Unit and integration tests for organizer.py
"""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from organizer import (
    EXTENSION_MAP,
    build_reverse_mapping,
    get_unique_target_path,
    organize_directory
)


class TestOrganizer(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory for testing
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)

    def tearDown(self):
        # Remove temporary directory after test
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_build_reverse_mapping(self):
        custom_map = {
            "Docs": [".PDF", ".txt"],
            "Pics": [".png"]
        }
        reverse = build_reverse_mapping(custom_map)
        self.assertEqual(reverse.get(".pdf"), "Docs")
        self.assertEqual(reverse.get(".txt"), "Docs")
        self.assertEqual(reverse.get(".png"), "Pics")

    def test_get_unique_target_path(self):
        # Create existing file
        file1 = self.test_path / "test.txt"
        file1.write_text("hello")

        unique_path = get_unique_target_path(self.test_path, "test.txt")
        self.assertEqual(unique_path.name, "test_1.txt")

        # Create test_1.txt and test unique path again
        file2 = self.test_path / "test_1.txt"
        file2.write_text("hello 1")

        unique_path2 = get_unique_target_path(self.test_path, "test.txt")
        self.assertEqual(unique_path2.name, "test_2.txt")

    def test_organize_directory_basic(self):
        # Create dummy files
        (self.test_path / "doc.pdf").write_text("PDF file")
        (self.test_path / "image.png").write_text("PNG file")
        (self.test_path / "video.mp4").write_text("MP4 file")
        (self.test_path / "archive.zip").write_text("ZIP file")
        (self.test_path / "script.py").write_text("Python file")
        (self.test_path / "audio.mp3").write_text("MP3 file")
        (self.test_path / "other.unknown").write_text("Unknown file")

        total_moved, category_counts, logs = organize_directory(
            target_folder=self.test_dir,
            dry_run=False,
            include_others=True
        )

        self.assertEqual(total_moved, 7)
        self.assertTrue((self.test_path / "Documents" / "doc.pdf").exists())
        self.assertTrue((self.test_path / "Images" / "image.png").exists())
        self.assertTrue((self.test_path / "Videos" / "video.mp4").exists())
        self.assertTrue((self.test_path / "Archives" / "archive.zip").exists())
        self.assertTrue((self.test_path / "Code" / "script.py").exists())
        self.assertTrue((self.test_path / "Audio" / "audio.mp3").exists())
        self.assertTrue((self.test_path / "Others" / "other.unknown").exists())

    def test_organize_directory_dry_run(self):
        # Create dummy file
        pdf_file = self.test_path / "test.pdf"
        pdf_file.write_text("PDF content")

        total_moved, category_counts, logs = organize_directory(
            target_folder=self.test_dir,
            dry_run=True,
            include_others=True
        )

        self.assertEqual(total_moved, 1)
        # Original file should still be in root directory
        self.assertTrue(pdf_file.exists())
        # Target directory should not be created
        self.assertFalse((self.test_path / "Documents").exists())

    def test_collision_handling_during_organize(self):
        # Create pre-existing file in Documents category folder
        doc_dir = self.test_path / "Documents"
        doc_dir.mkdir()
        (doc_dir / "report.pdf").write_text("Existing report")

        # Create new report.pdf in root test directory
        (self.test_path / "report.pdf").write_text("New report")

        total_moved, category_counts, logs = organize_directory(
            target_folder=self.test_dir,
            dry_run=False
        )

        self.assertEqual(total_moved, 1)
        self.assertTrue((doc_dir / "report.pdf").exists())
        self.assertTrue((doc_dir / "report_1.pdf").exists())


if __name__ == "__main__":
    unittest.main()
