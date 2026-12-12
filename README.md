# Telegram media downloader

Downloads files with selected extensions from a public Telegram channel's
message history. Only download content you have permission to save.

## Configure

1. Edit `CHANNEL` and `ALLOWED_EXTENSIONS` at the top of
   `download_telegram_media.py`. Use extension names such as `{"jpg", "mp3"}`;
   extensions are matched case-insensitively. A leading dot is optional.
2. Set `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` as Windows user environment
   variables. Do not put these credentials in the script or commit them.
3. Open a new PowerShell terminal after setting the environment variables.

## Install and run

From this directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python .\download_telegram_media.py
```

On the first run, Telethon may ask you to sign in and enter Telegram's
verification code. It saves the authorization in `telegram_session.session`;
keep that file private. Matching files are saved under a folder named after
the channel, then grouped into extension-named subfolders (for example,
`downloads\natukiy2\sty\`). When `CHANNEL` is a public Telegram link, the
channel username is used for the folder name. The script skips destination
files that already exist, so it can be run again to resume.
