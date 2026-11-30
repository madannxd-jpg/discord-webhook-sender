#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
  DISCORD WEBHOOK SENDER PRO
  Author   : madannxd-jpg
  GitHub   : https://github.com/madannxd-jpg/discord-webhook-sender
  License  : MIT
=============================================================================
"""

import sys
import os
import time
import json
import re
import shutil
import argparse
import urllib.request
import urllib.error
from datetime import datetime

# ANSI styling
RESET     = "\033[0m"
BOLD      = "\033[1m"
DIM       = "\033[2m"
ITALIC    = "\033[3m"

def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

# Vibrant Theme Palette
C_PURPLE  = rgb(168, 85, 247)
C_PINK    = rgb(236, 72, 153)
C_CYAN    = rgb(6, 182, 212)
C_BLUE    = rgb(59, 130, 246)
C_GREEN   = rgb(34, 197, 94)
C_YELLOW  = rgb(234, 179, 8)
C_RED     = rgb(239, 68, 68)
C_WHITE   = rgb(255, 255, 255)
C_GRAY    = rgb(156, 163, 175)
C_DARK    = rgb(75, 85, 99)

BANNER_LARGE = r"""
 ██████╗ ██╗███████╗ ██████╗ ██████╗ ██████╗ 
 ██╔══██╗██║██╔════╝██╔════╝██╔═══██╗██╔══██╗
 ██║  ██║██║███████╗██║     ██║   ██║██████╔╝
 ██║  ██║██║╚════██║██║     ██║   ██║██╔══██╗
 ██████╔╝██║███████║╚██████╗╚██████╔╝██║  ██║
 ╚═════╝ ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝
   ⚡ W E B H O O K   S E N D E R   P R O ⚡
"""

BANNER_MOBILE = r"""
  ╔══════════════════════════════════╗
  ║    ⚡ DISCORD WEBHOOK SENDER ⚡   ║
  ║           PRO EDITION            ║
  ╚══════════════════════════════════╝
"""

def get_term_width():
    try:
        return shutil.get_terminal_size((80, 24)).columns
    except Exception:
        return 80

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def animated_banner():
    clear_screen()
    w = get_term_width()
    banner = BANNER_LARGE if w >= 50 else BANNER_MOBILE
    colors = [C_PURPLE, C_PINK, C_CYAN, C_BLUE, C_GREEN]
    lines = banner.strip("\n").split("\n")
    for i, line in enumerate(lines):
        color = colors[i % len(colors)]
        print(f"{BOLD}{color}{line}{RESET}")
        time.sleep(0.02)
    
    line_w = min(max(w - 2, 20), 55)
    div = "─" * line_w
    print(f"{C_DARK}{div}{RESET}")
    print(f" {C_CYAN}By:{RESET} {C_WHITE}@madannxd-jpg{RESET}  |  {C_PINK}Ver:{RESET} {C_WHITE}v2.0 Pro{RESET}")
    print(f"{C_DARK}{div}{RESET}\n")

def spinner(text, duration=0.8):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        frame = frames[i % len(frames)]
        sys.stdout.write(f"\r  {C_CYAN}{frame}{RESET} {C_WHITE}{text}...{RESET} ")
        sys.stdout.flush()
        time.sleep(0.06)
        i += 1
    sys.stdout.write(f"\r  {C_GREEN}✔{RESET} {C_WHITE}{text}... Done!{RESET}\n")
    sys.stdout.flush()

def validate_webhook(url):
    pattern = r"^https:\/\/(?:ptb\.|canary\.)?discord(?:app)?\.com\/api\/webhooks\/\d+\/[A-Za-z0-9_-]+$"
    if not re.match(pattern, url.strip()):
        return False, "Invalid Webhook URL format.", None
    
    try:
        req = urllib.request.Request(
            url.strip(),
            headers={"User-Agent": "DiscordWebhookSender/2.0"}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status in [200, 204]:
                data = json.loads(response.read().decode())
                name = data.get("name", "Discord Webhook")
                return True, f"Found Webhook: '{name}'", name
            return False, f"Status code: {response.status}", None
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "Webhook not found (404) - deleted or wrong URL.", None
        elif e.code == 401:
            return False, "Unauthorized (401) - Invalid token.", None
        return False, f"Discord API HTTP {e.code}", None
    except Exception as e:
        return False, f"Connection note: {str(e)}", None

def send_webhook_message(url, content, username=None, avatar_url=None):
    payload = {"content": content}
    if username:
        payload["username"] = username
    if avatar_url:
        payload["avatar_url"] = avatar_url
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "DiscordWebhookSender/2.0"
        },
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            return True, response.status, None
    except urllib.error.HTTPError as e:
        retry_delay = 1.0
        if e.code == 429:
            try:
                body = json.loads(e.read().decode())
                retry_delay = float(body.get("retry_after", 1.0))
            except Exception:
                retry_delay = 1.2
        return False, e.code, retry_delay
    except Exception:
        return False, 500, None

def render_progress_bar(current, total, bar_length=15):
    percent = current / total
    filled = int(bar_length * percent)
    bar = f"{C_GREEN}█" * filled + f"{C_DARK}░" * (bar_length - filled)
    pct_str = f"{int(percent * 100):3d}%"
    return f"{bar}{RESET} {C_YELLOW}{pct_str}{RESET}"

def ask_user(prompt_title, default=None, is_int=False, is_float=False):
    while True:
        try:
            default_hint = f" {C_DARK}(Default: {default}){RESET}" if default is not None else ""
            print(f"\n{BOLD}{C_CYAN}┌───[{C_PINK}STEP{C_CYAN}]{RESET}")
            sys.stdout.write(f"{BOLD}{C_CYAN}└─➤ {C_WHITE}{prompt_title}{default_hint}: {RESET}")
            sys.stdout.flush()
            val = input().strip()

            if not val and default is not None:
                return default

            if not val:
                print(f"  {C_RED}✖ Input cannot be empty! Please provide a value.{RESET}")
                continue

            if is_int:
                try:
                    num = int(val)
                    if num <= 0:
                        print(f"  {C_RED}✖ Number must be greater than 0.{RESET}")
                        continue
                    return num
                except ValueError:
                    print(f"  {C_RED}✖ Invalid number! Please enter an integer.{RESET}")
                    continue

            if is_float:
                try:
                    num = float(val)
                    if num < 0:
                        print(f"  {C_RED}✖ Number cannot be negative.{RESET}")
                        continue
                    return num
                except ValueError:
                    print(f"  {C_RED}✖ Invalid number! Please enter a decimal or integer.{RESET}")
                    continue

            return val
        except (KeyboardInterrupt, EOFError):
            print(f"\n\n{C_RED}[!] Operation aborted by user. Exiting...{RESET}")
            sys.exit(0)

def dispatch_messages(webhook_url, message_content, message_count, delay=0.3, custom_name=None):
    print(f"\n{BOLD}{C_GREEN}🚀 INITIATING MESSAGE BROADCAST...{RESET}\n")
    sent_count = 0
    fail_count = 0
    start_time = time.time()
    w = get_term_width()
    bar_len = 10 if w < 50 else 18

    for i in range(1, message_count + 1):
        timestamp = datetime.now().strftime("%H:%M:%S")
        success, code, retry_wait = send_webhook_message(
            webhook_url,
            message_content,
            username=custom_name
        )

        # Discord 429 Rate Limit Cooldown
        if not success and retry_wait is not None and code == 429:
            sys.stdout.write(f"\r  {C_YELLOW}⚠ Cooldown: Waiting {retry_wait:.2f}s...{RESET}\n")
            sys.stdout.flush()
            time.sleep(retry_wait)
            success, code, _ = send_webhook_message(
                webhook_url,
                message_content,
                username=custom_name
            )

        if success:
            sent_count += 1
            status_text = f"{C_GREEN}[OK {code}]{RESET}"
        else:
            fail_count += 1
            status_text = f"{C_RED}[ERR {code}]{RESET}"

        bar = render_progress_bar(i, message_count, bar_length=bar_len)
        sys.stdout.write(f"\r  {C_DARK}[{timestamp}]{RESET} {status_text} {bar} {C_WHITE}({i}/{message_count}){RESET} ")
        sys.stdout.flush()

        if delay > 0 and i < message_count:
            time.sleep(delay)

    total_time = round(time.time() - start_time, 2)
    speed = round(sent_count / total_time, 2) if total_time > 0 else sent_count
    line_w = min(max(w - 2, 20), 55)
    div = "═" * line_w

    print("\n\n" + f"{C_DARK}{div}{RESET}")
    print(f"{BOLD}{C_GREEN}  🎉 BROADCAST COMPLETED! 🎉{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"  {C_CYAN}✔ Sent Successfully :{RESET} {BOLD}{C_GREEN}{sent_count}{RESET}")
    print(f"  {C_CYAN}✖ Failed Deliveries :{RESET} {BOLD}{C_RED if fail_count > 0 else C_GRAY}{fail_count}{RESET}")
    print(f"  {C_CYAN}⏱  Elapsed Duration  :{RESET} {C_YELLOW}{total_time}s{RESET}")
    print(f"  {C_CYAN}⚡ Dispatch Rate     :{RESET} {C_PINK}{speed} msg/sec{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"\n{C_PURPLE}★ Created by @madannxd-jpg ★{RESET}\n")

def interactive_mode():
    animated_banner()

    # Step 1: Webhook Link
    webhook_url = ""
    display_name = "Discord Webhook"
    while True:
        webhook_url = ask_user("Enter Discord Webhook Link")
        spinner("Checking Webhook", 0.6)
        is_ok, msg, name = validate_webhook(webhook_url)
        if is_ok:
            display_name = name or "Discord Webhook"
            print(f"  {C_GREEN}✔ Verified! Target: {BOLD}{display_name}{RESET}")
            break
        else:
            print(f"  {C_YELLOW}⚠ {msg}{RESET}")
            choice = ask_user("Options: [1] Try again  [2] Bypass & use anyway  [3] Exit", default="1")
            if choice == "2":
                print(f"  {C_YELLOW}Proceeding with given URL.{RESET}")
                break
            elif choice == "3":
                print(f"{C_RED}Exiting.{RESET}")
                sys.exit(0)

    # Step 2: Message to Send
    message_content = ask_user("Enter Message to send")

    # Step 3: Message Count
    message_count = ask_user("Enter Message Count", default=1, is_int=True)

    # Step 4: Delay (Interval)
    delay = ask_user("Delay between messages (seconds)", default=0.3, is_float=True)

    # Step 5: Optional Custom Webhook Username
    custom_name = ask_user("Custom Sender Name (Leave blank for default)", default="")
    custom_name = custom_name if custom_name else None

    # Overview
    w = get_term_width()
    line_w = min(max(w - 2, 20), 55)
    div = "─" * line_w

    print(f"\n{C_DARK}{div}{RESET}")
    print(f"{BOLD}{C_CYAN}  MISSION SUMMARY{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"  {C_PINK}Target :{RESET} {C_WHITE}{display_name} ({webhook_url[:22]}...){RESET}")
    print(f"  {C_PINK}Text   :{RESET} {C_YELLOW}\"{message_content[:30]}{'...' if len(message_content) > 30 else ''}\"{RESET}")
    print(f"  {C_PINK}Count  :{RESET} {C_GREEN}{message_count} msg{RESET}")
    print(f"  {C_PINK}Delay  :{RESET} {C_CYAN}{delay}s{RESET}")
    if custom_name:
        print(f"  {C_PINK}Sender :{RESET} {C_WHITE}{custom_name}{RESET}")
    print(f"{C_DARK}{div}{RESET}\n")

    confirm = ask_user("Start sending now? (y/n)", default="y")
    if confirm.lower() not in ["y", "yes"]:
        print(f"{C_YELLOW}[!] Aborted by user.{RESET}\n")
        sys.exit(0)

    dispatch_messages(webhook_url, message_content, message_count, delay, custom_name)

def main():
    parser = argparse.ArgumentParser(
        description="Discord Webhook Sender Pro - Send messages smoothly via Discord Webhooks."
    )
    parser.add_argument("-u", "--url", help="Discord Webhook URL")
    parser.add_argument("-m", "--message", help="Message content to send")
    parser.add_argument("-c", "--count", type=int, default=1, help="Number of messages to send (default: 1)")
    parser.add_argument("-d", "--delay", type=float, default=0.3, help="Delay between messages in seconds (default: 0.3)")
    parser.add_argument("-n", "--name", default=None, help="Custom Webhook sender name")

    args = parser.parse_args()

    if args.url and args.message:
        animated_banner()
        dispatch_messages(args.url, args.message, max(1, args.count), max(0.0, args.delay), args.name)
    else:
        interactive_mode()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C_RED}[!] Process interrupted. Goodbye!{RESET}\n")
        sys.exit(0)
