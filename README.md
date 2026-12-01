# Discord Multi-Webhook Sender Pro

A powerful terminal utility to send messages to single or multiple Discord channels simultaneously via webhooks.

## Features

- **Multi-Webhook Support**: Add multiple webhooks one-by-one, comma-separated, or from a `.txt` file.
- **Simultaneous (Turbo Parallel) Mode**: Send messages to all webhooks at the exact same time using multithreading.
- **Sequential Mode Option**: Send messages one webhook after another.
- **Rate-Limit (429) Auto-Cooldown**: Detects Discord rate limits per webhook and handles cooldowns cleanly.
- **Termux & Mobile Responsive**: Optimized for Android Termux portrait screens and desktop Linux/macOS.
- **Custom Display Name**: Option to override webhook bot names.

## Installation

### One-Line Automated Install (Linux / macOS / Termux)
```bash
curl -sSL https://raw.githubusercontent.com/madannxd-jpg/discord-webhook-sender/main/install.sh | bash
```

*(If the repository is private, pass your GitHub Personal Access Token in the header:)*
```bash
curl -sSL -H "Authorization: token YOUR_GITHUB_TOKEN" https://raw.githubusercontent.com/madannxd-jpg/discord-webhook-sender/main/install.sh | bash
```

### Manual Install
```bash
git clone https://github.com/madannxd-jpg/discord-webhook-sender.git
cd discord-webhook-sender
bash install.sh
```

## Usage

Run:
```bash
discord-sender
```

Or pass multiple webhooks via CLI:
```bash
discord-sender -u "WEBHOOK_1" "WEBHOOK_2" -m "Hello to all channels!" -c 5 -d 0.2
```

## Author
madannxd-jpg
