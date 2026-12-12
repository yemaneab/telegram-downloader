"""Download selected media from a public Telegram channel."""

from __future__ import annotations

import asyncio
import logging
import os
import re
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlsplit


# Edit these values before running the script.
CHANNEL = "Bekimusic3"
ALLOWED_EXTENSIONS = {"sty", "rgt", "pad"}
OUTPUT_DIR = Path(__file__).resolve().parent / "downloads"
SESSION_PATH = Path(__file__).resolve().parent / "telegram_session"

LOGGER = logging.getLogger("telegram_downloader")


def _normalized_extension(extension: Optional[str]) -> str:
    if not extension:
        return ""
    return extension.lower().lstrip(".")


def get_file_extension(file_info: object) -> str:
    """Return a lowercase extension from a Telegram file name or file metadata."""
    filename = getattr(file_info, "name", None) or ""
    basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
    extension = Path(basename).suffix
    if not extension:
        extension = getattr(file_info, "ext", None)
    return _normalized_extension(extension)


def is_allowed_file(file_info: object) -> bool:
    allowed_extensions = {
        _normalized_extension(extension) for extension in ALLOWED_EXTENSIONS
    }
    extension = get_file_extension(file_info)
    return bool(extension) and extension in allowed_extensions


def get_channel_folder_name(channel: str) -> str:
    channel_identifier = channel.strip()
    if "://" in channel_identifier:
        path_parts = [
            part for part in urlsplit(channel_identifier).path.split("/") if part
        ]
        if path_parts and path_parts[0].lower() == "s":
            path_parts = path_parts[1:]
        channel_identifier = path_parts[0] if path_parts else ""

    channel_identifier = channel_identifier.lstrip("@")
    channel_identifier = re.sub(
        r'[<>:"/\\|?*\x00-\x1f]', "_", channel_identifier
    ).strip(" .")
    if not channel_identifier:
        raise ValueError("A channel name is required for its destination folder.")
    return channel_identifier


def get_destination_directory(channel: str, extension: str) -> Path:
    normalized_extension = _normalized_extension(extension)
    if not normalized_extension:
        raise ValueError("A file extension is required for its destination folder.")
    return OUTPUT_DIR / get_channel_folder_name(channel) / normalized_extension


def make_destination_name(message_id: int, file_info: object, extension: str) -> str:
    """Build a message-specific filename safe to use on Windows."""
    filename = getattr(file_info, "name", None) or ""
    basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
    safe_basename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", basename).strip(" .")
    if not safe_basename:
        safe_basename = f"media.{extension}"
    elif not Path(safe_basename).suffix:
        safe_basename = f"{safe_basename}.{extension}"
    return f"{message_id}_{safe_basename}"


def get_credentials() -> Tuple[int, str]:
    api_id_value = os.environ.get("TELEGRAM_API_ID")
    api_hash = os.environ.get("TELEGRAM_API_HASH")
    if not api_id_value or not api_hash:
        raise RuntimeError(
            "Set TELEGRAM_API_ID and TELEGRAM_API_HASH in your environment."
        )

    try:
        api_id = int(api_id_value)
    except ValueError as error:
        raise RuntimeError("TELEGRAM_API_ID must be an integer.") from error
    return api_id, api_hash


async def download_channel_media() -> None:
    if not CHANNEL or CHANNEL == "YOUR_PUBLIC_CHANNEL_USERNAME":
        raise RuntimeError(
            "Edit CHANNEL in this script and set it to a public channel username or link."
        )
    if not ALLOWED_EXTENSIONS:
        raise RuntimeError("Add at least one extension to ALLOWED_EXTENSIONS.")

    api_id, api_hash = get_credentials()

    try:
        from telethon import TelegramClient
    except ImportError as error:
        raise RuntimeError(
            "Telethon is not installed. Run: python -m pip install -r requirements.txt"
        ) from error

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    async with TelegramClient(str(SESSION_PATH), api_id, api_hash) as client:
        await client.start()
        channel = await client.get_entity(CHANNEL)
        downloaded = 0
        skipped = 0

        async for message in client.iter_messages(channel, reverse=True):
            file_info = message.file
            if file_info is None or not is_allowed_file(file_info):
                skipped += 1
                continue

            extension = get_file_extension(file_info)
            destination_dir = get_destination_directory(CHANNEL, extension)
            destination_dir.mkdir(parents=True, exist_ok=True)
            destination = destination_dir / make_destination_name(
                message.id, file_info, extension
            )
            if destination.exists():
                LOGGER.info("Already downloaded; skipping %s", destination.name)
                skipped += 1
                continue

            temporary_destination = destination.with_name(destination.name + ".part")
            LOGGER.info("Downloading message %s (%s)", message.id, extension)
            result = await client.download_media(
                message, file=str(temporary_destination)
            )
            if result is None:
                raise RuntimeError(
                    f"Telegram did not return a downloaded file for message {message.id}."
                )
            temporary_destination.replace(destination)
            downloaded += 1

    LOGGER.info(
        "Finished: downloaded %s file(s); skipped %s message(s).",
        downloaded,
        skipped,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    asyncio.run(download_channel_media())


if __name__ == "__main__":
    main()
