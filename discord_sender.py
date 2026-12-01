#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
  DISCORD MULTI-WEBHOOK SENDER PRO
  Author   : madannxd-jpg
  GitHub   : https://github.com/madannxd-jpg/discord-webhook-sender
  Features : Multi-Webhook support, Simultaneous Parallel Dispatching,
             Rate Limit (429) Auto-Cooldown, Animated Terminal UI.
=============================================================================
"""

import sys
import os
import time
import json
import re
import shutil
import argparse
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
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
C_MAGENTA = rgb(236, 72, 153)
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
   ⚡ M U L T I - W E B H O O K   P R O ⚡
"""

BANNER_MOBILE = r"""
  ╔══════════════════════════════════╗
  ║   ⚡ MULTI-WEBHOOK SENDER ⚡     ║
  ║      SIMULTANEOUS DISPATCH       ║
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
    print(f" {C_CYAN}Multi-Webhook & Turbo Parallel Dispatcher{RESET}")
    print(f" {C_MAGENTA}Developer :{RESET} {C_WHITE}@madannxd-jpg{RESET}  |  {C_PINK}Ver:{RESET} {C_WHITE}v3.0 Multi{RESET}")
    print(f"{C_DARK}{div}{RESET}\n")

def spinner(text, duration=0.6):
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

def validate_single_webhook(url):
    pattern = r"^https:\/\/(?:ptb\.|canary\.)?discord(?:app)?\.com\/api\/webhooks\/\d+\/[A-Za-z0-9_-]+$"
    if not re.match(pattern, url.strip()):
        return False, "Invalid URL structure", "Unknown"
    
    try:
        req = urllib.request.Request(
            url.strip(),
            headers={"User-Agent": "DiscordMultiWebhookSender/3.0"}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            if response.status in [200, 204]:
                data = json.loads(response.read().decode())
                name = data.get("name", "Webhook")
                return True, "Valid", name
            return False, f"HTTP {response.status}", "Unknown"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "404 Not Found (Deleted)", "Unknown"
        elif e.code == 401:
            return False, "401 Unauthorized", "Unknown"
        return False, f"HTTP {e.code}", "Unknown"
    except Exception as e:
        return True, "Connection Warning (Proceeding)", "Webhook"

def send_to_webhook(url, content, username=None):
    payload = {"content": content}
    if username:
        payload["username"] = username
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "DiscordMultiWebhookSender/3.0"
        },
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=7) as response:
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
    percent = min(1.0, current / total) if total > 0 else 1.0
    filled = int(bar_length * percent)
    bar = f"{C_GREEN}█" * filled + f"{C_DARK}░" * (bar_length - filled)
    pct_str = f"{int(percent * 100):3d}%"
    return f"{bar}{RESET} {C_YELLOW}{pct_str}{RESET}"

def ask_user(prompt_title, default=None, is_int=False, is_float=False):
    while True:
        try:
            default_hint = f" {C_DARK}(Default: {default}){RESET}" if default is not None else ""
            print(f"\n{BOLD}{C_CYAN}┌───[{C_PINK}INPUT{C_CYAN}]{RESET}")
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

def collect_webhooks_interactive():
    print(f"\n{BOLD}{C_CYAN}┌───[{C_MAGENTA}WEBHOOK SETUP{C_CYAN}]{RESET}")
    print(f"{C_WHITE}How would you like to enter your Discord Webhooks?{RESET}")
    print(f"  {C_GREEN}[1]{RESET} Paste one by one (type 'done' when finished)")
    print(f"  {C_GREEN}[2]{RESET} Paste multiple webhooks comma-separated (in one line)")
    print(f"  {C_GREEN}[3]{RESET} Load from a text file (.txt)")
    
    choice = ask_user("Select Option [1/2/3]", default="1")
    webhooks = []

    if choice == "2":
        raw = ask_user("Paste comma-separated Webhook URLs")
        for u in raw.split(","):
            u = u.strip()
            if u and u not in webhooks:
                webhooks.append(u)
    elif choice == "3":
        file_path = ask_user("Enter file path (e.g. webhooks.txt)")
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    u = line.strip()
                    if u and u.startswith("http") and u not in webhooks:
                        webhooks.append(u)
            print(f"  {C_GREEN}✔ Loaded {len(webhooks)} webhooks from file!{RESET}")
        else:
            print(f"  {C_RED}✖ File not found. Switching to manual input.{RESET}")
            choice = "1"

    if choice == "1" or not webhooks:
        print(f"\n{C_GRAY}Enter each webhook link. When finished, just type {BOLD}'done'{RESET}{C_GRAY} or press Enter on empty line:{RESET}")
        count = 1
        while True:
            sys.stdout.write(f"  {C_CYAN}[Webhook #{count}]{RESET} ➤ ")
            sys.stdout.flush()
            link = input().strip()
            if not link or link.lower() in ["done", "d", "exit", "q"]:
                if len(webhooks) > 0:
                    break
                else:
                    print(f"    {C_RED}✖ At least 1 webhook is required!{RESET}")
                    continue
            if link not in webhooks:
                webhooks.append(link)
                count += 1
            else:
                print(f"    {C_YELLOW}⚠ Duplicate webhook ignored.{RESET}")

    # Validate collected webhooks
    print(f"\n{C_CYAN}Verifying {len(webhooks)} webhook link(s)...{RESET}")
    verified_targets = []
    for idx, u in enumerate(webhooks, 1):
        is_ok, status_msg, name = validate_single_webhook(u)
        short_url = u.split("/")[-1][:12]
        if is_ok:
            print(f"  {C_GREEN}✔ [{idx}/{len(webhooks)}]{RESET} {C_WHITE}{name}{RESET} {C_DARK}(...{short_url}){RESET}")
            verified_targets.append({"url": u, "name": name})
        else:
            print(f"  {C_YELLOW}⚠ [{idx}/{len(webhooks)}]{RESET} {C_YELLOW}{status_msg}{RESET} {C_DARK}(...{short_url}){RESET}")
            # Keep anyway
            verified_targets.append({"url": u, "name": f"Webhook #{idx}"})

    return verified_targets

def execute_parallel_broadcast(targets, message, rounds, delay=0.3, custom_name=None, mode="parallel"):
    total_targets = len(targets)
    total_expected = total_targets * rounds

    w = get_term_width()
    line_w = min(max(w - 2, 20), 55)
    div = "═" * line_w

    print(f"\n{BOLD}{C_GREEN}🚀 INITIATING BROADCAST ({mode.upper()} MODE)...{RESET}")
    print(f"  {C_CYAN}• Targets    :{RESET} {C_WHITE}{total_targets} Webhook(s){RESET}")
    print(f"  {C_CYAN}• Rounds     :{RESET} {C_WHITE}{rounds} per webhook ({total_expected} total msgs){RESET}")
    print(f"  {C_CYAN}• Mode       :{RESET} {BOLD}{C_PINK}{'SIMULTANEOUS (ALL AT ONCE)' if mode == 'parallel' else 'SEQUENTIAL'}{RESET}")
    print(f"{C_DARK}{div}{RESET}\n")

    stats = {
        "sent": 0,
        "failed": 0,
        "lock": threading.Lock()
    }
    start_time = time.time()
    bar_len = 10 if w < 50 else 18

    def worker_send(target, round_num):
        url = target["url"]
        name = target["name"]
        success, code, retry_wait = send_to_webhook(url, message, username=custom_name)

        if not success and code == 429 and retry_wait:
            time.sleep(retry_wait)
            success, code, _ = send_to_webhook(url, message, username=custom_name)

        with stats["lock"]:
            if success:
                stats["sent"] += 1
            else:
                stats["failed"] += 1
            current_done = stats["sent"] + stats["failed"]
            timestamp = datetime.now().strftime("%H:%M:%S")
            bar = render_progress_bar(current_done, total_expected, bar_length=bar_len)
            tag = f"{C_GREEN}[OK]{RESET}" if success else f"{C_RED}[FAIL]{RESET}"
            sys.stdout.write(
                f"\r  {C_DARK}[{timestamp}]{RESET} {tag} {bar} "
                f"{C_WHITE}({current_done}/{total_expected}){RESET} "
            )
            sys.stdout.flush()

    # Execution Loop across rounds
    for r in range(1, rounds + 1):
        if mode == "parallel":
            # Fire all webhooks at the exact same time using ThreadPool
            with ThreadPoolExecutor(max_workers=min(32, total_targets)) as executor:
                futures = [executor.submit(worker_send, target, r) for target in targets]
                for f in as_completed(futures):
                    pass
        else:
            # Sequential one by one
            for target in targets:
                worker_send(target, r)

        if delay > 0 and r < rounds:
            time.sleep(delay)

    total_time = round(time.time() - start_time, 2)
    speed = round(stats["sent"] / total_time, 2) if total_time > 0 else stats["sent"]

    print("\n\n" + f"{C_DARK}{div}{RESET}")
    print(f"{BOLD}{C_GREEN}  🎉 BROADCAST MISSION COMPLETE! 🎉{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"  {C_CYAN}✔ Successfully Sent :{RESET} {BOLD}{C_GREEN}{stats['sent']}{RESET}")
    print(f"  {C_CYAN}✖ Total Failed       :{RESET} {BOLD}{C_RED if stats['failed'] > 0 else C_GRAY}{stats['failed']}{RESET}")
    print(f"  {C_CYAN}⏱  Total Duration    :{RESET} {C_YELLOW}{total_time}s{RESET}")
    print(f"  {C_CYAN}⚡ Overall Speed     :{RESET} {C_PINK}{speed} msg/sec{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"\n{C_PURPLE}★ Multi-Webhook Sender Pro by @madannxd-jpg ★{RESET}\n")

def interactive_mode():
    animated_banner()

    # Step 1: Collect multiple webhooks
    targets = collect_webhooks_interactive()
    if not targets:
        print(f"{C_RED}No webhooks provided. Exiting.{RESET}")
        sys.exit(1)

    # Step 2: Message Content
    message_content = ask_user("Enter Message to send")

    # Step 3: Message Count (per webhook)
    message_count = ask_user(f"Message Count (Rounds per webhook)", default=1, is_int=True)

    # Step 4: Dispatch Mode (Simultaneous vs Sequential)
    print(f"\n{BOLD}{C_CYAN}┌───[{C_PINK}DISPATCH MODE{C_CYAN}]{RESET}")
    print(f"  {C_GREEN}[1]{RESET} {BOLD}Simultaneous (Turbo Parallel){RESET} - All webhooks fire at the exact same time!")
    print(f"  {C_GREEN}[2]{RESET} Sequential - One webhook after another")
    mode_choice = ask_user("Select Mode [1/2]", default="1")
    mode = "parallel" if mode_choice == "1" else "sequential"

    # Step 5: Delay (Interval between rounds)
    delay = ask_user("Delay between rounds in seconds (e.g. 0.2)", default=0.2, is_float=True)

    # Step 6: Custom Bot Display Name (Optional)
    custom_name = ask_user("Custom Sender Name (Leave blank for default)", default="")
    custom_name = custom_name if custom_name else None

    # Overview confirmation
    w = get_term_width()
    line_w = min(max(w - 2, 20), 55)
    div = "─" * line_w

    print(f"\n{C_DARK}{div}{RESET}")
    print(f"{BOLD}{C_CYAN}  MISSION PREVIEW{RESET}")
    print(f"{C_DARK}{div}{RESET}")
    print(f"  {C_PINK}Total Webhooks :{RESET} {C_WHITE}{len(targets)}{RESET}")
    print(f"  {C_PINK}Text Content   :{RESET} {C_YELLOW}\"{message_content[:30]}{'...' if len(message_content) > 30 else ''}\"{RESET}")
    print(f"  {C_PINK}Count / Webhook:{RESET} {C_GREEN}{message_count} round(s){RESET} {C_DARK}(Total: {len(targets) * message_count} msgs){RESET}")
    print(f"  {C_PINK}Dispatch Type  :{RESET} {C_CYAN}{'Simultaneous Parallel' if mode == 'parallel' else 'Sequential'}{RESET}")
    print(f"  {C_PINK}Interval Delay :{RESET} {C_CYAN}{delay}s{RESET}")
    if custom_name:
        print(f"  {C_PINK}Custom Name    :{RESET} {C_WHITE}{custom_name}{RESET}")
    print(f"{C_DARK}{div}{RESET}\n")

    confirm = ask_user("Launch broadcast now? (y/n)", default="y")
    if confirm.lower() not in ["y", "yes"]:
        print(f"{C_YELLOW}[!] Aborted by user.{RESET}\n")
        sys.exit(0)

    execute_parallel_broadcast(targets, message_content, message_count, delay, custom_name, mode=mode)

def main():
    parser = argparse.ArgumentParser(
        description="Discord Multi-Webhook Sender Pro - Send messages to multiple Discord Webhooks simultaneously."
    )
    parser.add_argument("-u", "--urls", nargs="+", help="One or more Discord Webhook URLs (space-separated or comma-separated)")
    parser.add_argument("-m", "--message", help="Message content to send")
    parser.add_argument("-c", "--count", type=int, default=1, help="Rounds per webhook (default: 1)")
    parser.add_argument("-d", "--delay", type=float, default=0.2, help="Delay between rounds in seconds (default: 0.2)")
    parser.add_argument("-n", "--name", default=None, help="Custom Webhook sender name")
    parser.add_argument("--sequential", action="store_true", help="Send sequentially instead of parallel")

    args = parser.parse_args()

    if args.urls and args.message:
        raw_list = []
        for item in args.urls:
            for sub in item.split(","):
                sub = sub.strip()
                if sub and sub not in raw_list:
                    raw_list.append(sub)
        
        targets = [{"url": u, "name": f"Webhook #{i}"} for i, u in enumerate(raw_list, 1)]
        mode = "sequential" if args.sequential else "parallel"
        animated_banner()
        execute_parallel_broadcast(targets, args.message, max(1, args.count), max(0.0, args.delay), args.name, mode=mode)
    else:
        interactive_mode()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C_RED}[!] Process interrupted. Goodbye!{RESET}\n")
        sys.exit(0)
