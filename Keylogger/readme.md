# Activity Logger

A cross-platform Python application that monitors and logs keyboard activity, mouse clicks, and active window changes, then emails the logs periodically.

## Features

- **Keystroke logging** - Records all keyboard input
- **Mouse click tracking** - Logs click coordinates and timestamps
- **Window monitoring** - Tracks active applications and window titles
- **Automated email reports** - Sends logs via email at configurable intervals
- **Cross-platform** - Supports Windows, macOS, and Linux

## Requirements

```bash
pip install pynput python-dotenv
```

**Platform-specific:**
- **Windows**: `pip install pywin32 psutil`
- **macOS**: `pip install pyobjc-framework-Cocoa`
- **Linux**: Install `xdotool` (`sudo apt install xdotool`)

## Configuration

Create a `.env` file in the project directory:

```env
SENDER_EMAIL=your_email@gmail.com
RECEIVER_EMAIL=recipient@example.com
EMAIL_PASSWORD=your_app_password
SEND_INTERVAL_SECONDS=60
EMAIL_SUBJECT=Activity Log Report
EMAIL_BODY=Please find the attached activity log file.
LOG_FILENAME=activityLog.txt
```

**Note:** For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password.

## Usage

```bash
python activity_logger.py
```

Press `Ctrl+C` to stop the logger.

## Output

Logs are saved to `keyfile.txt` and include:
- Timestamps for window changes
- Keystroke sequences
- Mouse click events with coordinates