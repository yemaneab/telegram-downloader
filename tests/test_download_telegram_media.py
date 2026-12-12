import unittest
from types import SimpleNamespace
from unittest.mock import patch

import download_telegram_media as downloader


class DownloadTelegramMediaTests(unittest.TestCase):
    def test_extension_matching_is_case_insensitive(self) -> None:
        file_info = SimpleNamespace(name="Track.MP3", ext=".bin")

        self.assertEqual(downloader.get_file_extension(file_info), "mp3")
        with patch.object(downloader, "ALLOWED_EXTENSIONS", {"mp3"}):
            self.assertTrue(downloader.is_allowed_file(file_info))

    def test_extensionless_name_uses_telegram_file_extension(self) -> None:
        file_info = SimpleNamespace(name="photo", ext=".JPG")

        self.assertEqual(downloader.get_file_extension(file_info), "jpg")
        with patch.object(downloader, "ALLOWED_EXTENSIONS", {"jpg"}):
            self.assertTrue(downloader.is_allowed_file(file_info))

    def test_destination_directory_uses_normalized_extension(self) -> None:
        destination = downloader.get_destination_directory("STY")

        self.assertEqual(destination, downloader.OUTPUT_DIR / "sty")

    def test_destination_name_uses_only_the_safe_basename(self) -> None:
        file_info = SimpleNamespace(name=r"..\..\folder\song.mp3", ext=".mp3")

        destination = downloader.make_destination_name(42, file_info, "mp3")

        self.assertEqual(destination, "42_song.mp3")

    def test_destination_name_adds_extension_when_missing(self) -> None:
        file_info = SimpleNamespace(name="voice-message", ext=".mp3")

        destination = downloader.make_destination_name(7, file_info, "mp3")

        self.assertEqual(destination, "7_voice-message.mp3")


if __name__ == "__main__":
    unittest.main()
