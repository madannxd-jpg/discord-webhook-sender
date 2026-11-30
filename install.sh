#!/usr/bin/env bash
# ==============================================================================
#  DISCORD WEBHOOK SENDER PRO - AUTOMATED ANIMATED INSTALLER
#  Author   : madannxd-jpg
#  GitHub   : https://github.com/madannxd-jpg/discord-webhook-sender
# ==============================================================================

# Colors & Formatting
ESC="\033["
RESET="${ESC}0m"
BOLD="${ESC}1m"
DIM="${ESC}2m"
ITALIC="${ESC}3m"
BLINK="${ESC}5m"

# 24-bit TrueColor / ANSI High-intensity Colors
C_CYAN="${ESC}38;2;6;182;212m"
C_MAGENTA="${ESC}38;2;236;72;153m"
C_PURPLE="${ESC}38;2;168;85;247m"
C_GREEN="${ESC}38;2;34;197;94m"
C_YELLOW="${ESC}38;2;234;179;8m"
C_RED="${ESC}38;2;239;68;68m"
C_WHITE="${ESC}38;2;255;255;255m"
C_GRAY="${ESC}38;2;156;163;175m"
C_DARK="${ESC}38;2;55;65;81m"

clear 2>/dev/null || true

# Animated Banner
echo -e "${BOLD}${C_PURPLE}"
cat << "EOF"
  ██████╗ ██╗███████╗ ██████╗ ██████╗ ██████╗ 
  ██╔══██╗██║██╔════╝██╔════╝██╔═══██╗██╔══██╗
  ██║  ██║██║███████╗██║     ██║   ██║██████╔╝
  ██║  ██║██║╚════██║██║     ██║   ██║██╔══██╗
  ██████╔╝██║███████║╚██████╗╚██████╔╝██║  ██║
  ╚═════╝ ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝
EOF
echo -e "${RESET}"

echo -e "${C_DARK}══════════════════════════════════════════════════════════════${RESET}"
echo -e " ${BOLD}${C_CYAN}⚡ DISCORD WEBHOOK SENDER PRO - INSTALLER SUITE ⚡${RESET}"
echo -e " ${C_MAGENTA}Developed by : @madannxd-jpg${RESET}  |  ${C_GRAY}Repo: madannxd-jpg/discord-webhook-sender${RESET}"
echo -e "${C_DARK}══════════════════════════════════════════════════════════════${RESET}\n"

# Spinner Helper
run_spinner() {
    local text="$1"
    local duration="$2"
    local chars=("⠋" "⠙" "⠹" "⠸" "⠼" "⠴" "⠦" "⠧" "⠇" "⠏")
    local end_time=$((SECONDS + duration))
    
    while [ $SECONDS -lt $end_time ]; do
        for c in "${chars[@]}"; do
            printf "\r  ${C_CYAN}%s${RESET} ${C_WHITE}%s...${RESET} " "$c" "$text"
            sleep 0.08
        done
    done
    printf "\r  ${C_GREEN}✔${RESET} ${C_WHITE}%s... Done!${RESET}\n" "$text"
}

# Progress Bar Helper
show_progress_bar() {
    local title="$1"
    local total=25
    for ((i=1; i<=total; i++)); do
        local percent=$((i * 100 / total))
        local filled=$(printf "%0.s█" $(seq 1 $i))
        local empty=$(printf "%0.s░" $(seq 1 $((total - i))))
        printf "\r  ${C_PURPLE}[%s]${RESET} ${C_GREEN}%s${C_DARK}%s${RESET} ${C_YELLOW}%3d%%${RESET} " "$title" "$filled" "$empty" "$percent"
        sleep 0.03
    done
    echo ""
}

# Step 1: Detect System & OS
run_spinner "Detecting system environment and platform" 1
OS="$(uname -s)"
case "$OS" in
    Linux*)     PLATFORM="Linux";;
    Darwin*)    PLATFORM="macOS";;
    CYGWIN*)    PLATFORM="Cygwin";;
    MINGW*)     PLATFORM="MinGW";;
    *)          PLATFORM="Unknown";;
esac
echo -e "    ${C_GRAY}↳ Platform detected: ${C_CYAN}${PLATFORM} (${OS})${RESET}"

# Step 2: Check Python3 Requirement
run_spinner "Verifying Python 3 availability" 1
if ! command -v python3 &>/dev/null; then
    echo -e "\n  ${C_YELLOW}⚠ Python 3 is not found. Attempting to install automatically...${RESET}"
    if command -v apt-get &>/dev/null; then
        sudo apt-get update && sudo apt-get install -y python3 curl
    elif command -v pkg &>/dev/null; then
        pkg install -y python curl
    elif command -v brew &>/dev/null; then
        brew install python
    elif command -v dnf &>/dev/null; then
        sudo dnf install -y python3
    elif command -v pacman &>/dev/null; then
        sudo pacman -Sy --noconfirm python
    else
        echo -e "  ${C_RED}✖ Python 3 is required but could not be installed automatically.${RESET}"
        echo -e "  ${C_YELLOW}Please install Python 3 manually and re-run this script.${RESET}"
        exit 1
    fi
fi
PY_VER=$(python3 --version 2>&1)
echo -e "    ${C_GRAY}↳ Python runtime: ${C_GREEN}${PY_VER}${RESET}"

# Step 3: Setup Target Directories
INSTALL_DIR="$HOME/.discord-webhook-sender"
BIN_DIR="/usr/local/bin"

if [ ! -w "/usr/local/bin" ] && [ "$EUID" -ne 0 ]; then
    BIN_DIR="$HOME/.local/bin"
    mkdir -p "$BIN_DIR"
fi

mkdir -p "$INSTALL_DIR"
run_spinner "Configuring installation directories" 1

# Step 4: Download Tool Files
show_progress_bar "Downloading Core Modules"
SRC_URL="https://raw.githubusercontent.com/madannxd-jpg/discord-webhook-sender/main/discord_sender.py"

# Download with curl or fallback
if command -v curl &>/dev/null; then
    curl -sSL "$SRC_URL" -o "$INSTALL_DIR/discord_sender.py"
elif command -v wget &>/dev/null; then
    wget -qO "$INSTALL_DIR/discord_sender.py" "$SRC_URL"
fi

# Fallback check
if [ ! -s "$INSTALL_DIR/discord_sender.py" ]; then
    # If downloading from remote is still being pushed or offline, copy local if exists
    if [ -f "./discord_sender.py" ]; then
        cp "./discord_sender.py" "$INSTALL_DIR/discord_sender.py"
    else
        echo -e "  ${C_RED}✖ Failed to fetch discord_sender.py from repository.${RESET}"
        exit 1
    fi
fi

chmod +x "$INSTALL_DIR/discord_sender.py"

# Step 5: Create Launcher Executable
run_spinner "Creating global command symlinks" 1

LAUNCHER="$INSTALL_DIR/discord-sender"
cat << 'EOF' > "$LAUNCHER"
#!/usr/bin/env bash
python3 "$HOME/.discord-webhook-sender/discord_sender.py" "$@"
EOF
chmod +x "$LAUNCHER"

# Link to /usr/local/bin or ~/.local/bin
if [ -w "$BIN_DIR" ]; then
    ln -sf "$LAUNCHER" "$BIN_DIR/discord-sender"
    ln -sf "$LAUNCHER" "$BIN_DIR/webhook-sender"
    LINK_OK=true
elif command -v sudo &>/dev/null && [ -t 0 ]; then
    sudo ln -sf "$LAUNCHER" "/usr/local/bin/discord-sender" 2>/dev/null && LINK_OK=true
    sudo ln -sf "$LAUNCHER" "/usr/local/bin/webhook-sender" 2>/dev/null
else
    mkdir -p "$HOME/.local/bin"
    ln -sf "$LAUNCHER" "$HOME/.local/bin/discord-sender"
    ln -sf "$LAUNCHER" "$HOME/.local/bin/webhook-sender"
    BIN_DIR="$HOME/.local/bin"
    LINK_OK=true
fi

# Add alias to shell profiles if not in PATH
for RC in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.profile"; do
    if [ -f "$RC" ]; then
        if ! grep -q "discord-sender" "$RC"; then
            echo "export PATH=\"\$PATH:$BIN_DIR\"" >> "$RC"
            echo "alias discord-sender=\"python3 $INSTALL_DIR/discord_sender.py\"" >> "$RC"
            echo "alias webhook-sender=\"python3 $INSTALL_DIR/discord_sender.py\"" >> "$RC"
        fi
    fi
done

# Step 6: Installation Success Screen
echo -e "\n${C_DARK}══════════════════════════════════════════════════════════════${RESET}"
echo -e "${BOLD}${C_GREEN}  🎉 INSTALLATION COMPLETED SUCCESSFULLY! 🎉${RESET}"
echo -e "${C_DARK}══════════════════════════════════════════════════════════════${RESET}"
echo -e "  ${C_CYAN}Binary Path    :${RESET} ${C_WHITE}$INSTALL_DIR/discord_sender.py${RESET}"
echo -e "  ${C_CYAN}Terminal Cmd   :${RESET} ${BOLD}${C_YELLOW}discord-sender${RESET} ${C_GRAY}or${RESET} ${BOLD}${C_YELLOW}webhook-sender${RESET}"
echo -e "  ${C_CYAN}Direct Python  :${RESET} ${C_WHITE}python3 ~/.discord-webhook-sender/discord_sender.py${RESET}"
echo -e "${C_DARK}══════════════════════════════════════════════════════════════${RESET}\n"

echo -e "${BOLD}${C_CYAN}How to run:${RESET}"
echo -e "  Just type ${BOLD}${C_GREEN}discord-sender${RESET} in any terminal window and press Enter!\n"

# Check if user wants to launch right away
RUN_NOW="n"
if [ -t 0 ] || [ -c /dev/tty ]; then
    printf "${BOLD}${C_MAGENTA}» Do you want to launch Discord Webhook Sender now? (y/n) [n]: ${RESET}"
    read -t 10 -r RUN_NOW < /dev/tty 2>/dev/null || RUN_NOW="n"
fi

if [[ "$RUN_NOW" =~ ^[Yy]$ ]]; then
    python3 "$INSTALL_DIR/discord_sender.py"
fi
