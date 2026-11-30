# Discord Webhook Tool

A terminal utility to send messages to Discord channels via webhooks.

## Installation

Run this command in your terminal:

```bash
curl -sSL https://raw.githubusercontent.com/madannxd-jpg/discord-webhook-sender/main/install.sh | bash
```

## Features

- Interactive prompt for webhook link, message, and repetition count.
- Animated progress bar and transmission status.
- Automatic rate-limit handling.
- Command-line flags for automation.

## Usage

After installation, run:
```bash
discord-sender
```

Or run directly with flags:
```bash
discord-sender --url "YOUR_WEBHOOK_URL" --message "Hello" --count 3 --delay 0.5
```

## Author
madannxd-jpg
