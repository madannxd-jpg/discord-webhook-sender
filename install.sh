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

# Responsive Banner
TERM_COLS=$(tput cols 2>/dev/null || echo 80)

echo -e "${BOLD}${C_PURPLE}"
if [ "$TERM_COLS" -ge 50 ]; then
cat << "EOF"
  ██████╗ ██╗███████╗ ██████╗ ██████╗ ██████╗ 
  ██╔══██╗██║██╔════╝██╔════╝██╔═══██╗██╔══██╗
  ██║  ██║██║███████╗██║     ██║   ██║██████╔╝
  ██║  ██║██║╚════██║██║     ██║   ██║██╔══██╗
  ██████╔╝██║███████║╚██████╗╚██████╔╝██║  ██║
  ╚═════╝ ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝
EOF
else
cat << "EOF"
  ╔══════════════════════════════════╗
  ║    ⚡ DISCORD WEBHOOK SENDER ⚡   ║
  ║         INSTALLER PRO            ║
  ╚══════════════════════════════════╝
EOF
fi
echo -e "${RESET}"

DIV_LEN=$(( TERM_COLS < 55 ? TERM_COLS - 2 : 55 ))
DIV_LINE=$(printf '═%.0s' $(seq 1 "$DIV_LEN"))

echo -e "${C_DARK}${DIV_LINE}${RESET}"
echo -e " ${BOLD}${C_CYAN}⚡ WEBHOOK SENDER INSTALLER ⚡${RESET}"
echo -e " ${C_MAGENTA}Developer : @madannxd-jpg${RESET}"
echo -e "${C_DARK}${DIV_LINE}${RESET}\n"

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
    local total=20
    for ((i=1; i<=total; i++)); do
        local percent=$((i * 100 / total))
        local filled=$(printf "%0.s█" $(seq 1 $i))
        local empty=$(printf "%0.s░" $(seq 1 $((total - i))))
        printf "\r  ${C_PURPLE}[%s]${RESET} ${C_GREEN}%s${C_DARK}%s${RESET} ${C_YELLOW}%3d%%${RESET} " "$title" "$filled" "$empty" "$percent"
        sleep 0.03
    done
    echo ""
}

# Step 1: Detect Environment (Termux / Linux / macOS)
run_spinner "Detecting platform environment" 1
PLATFORM="Linux"
if [ -n "$PREFIX" ] && [ -d "$PREFIX/bin" ]; then
    PLATFORM="Android Termux"
elif [ "$(uname -s)" = "Darwin" ]; then
    PLATFORM="macOS"
fi
echo -e "    ${C_GRAY}↳ Platform detected: ${C_CYAN}${PLATFORM}${RESET}"

# Step 2: Check Python availability
run_spinner "Verifying Python environment" 1
if ! command -v python3 &>/dev/null && ! command -v python &>/dev/null; then
    echo -e "\n  ${C_YELLOW}⚠ Python is missing. Installing...${RESET}"
    if command -v pkg &>/dev/null; then
        pkg install -y python curl
    elif command -v apt-get &>/dev/null; then
        sudo apt-get update && sudo apt-get install -y python3 curl
    elif command -v brew &>/dev/null; then
        brew install python
    else
        echo -e "  ${C_RED}✖ Could not auto-install Python. Please install python manually.${RESET}"
        exit 1
    fi
fi

PYTHON_CMD="python3"
if ! command -v python3 &>/dev/null; then
    PYTHON_CMD="python"
fi
echo -e "    ${C_GRAY}↳ Python binary: ${C_GREEN}${PYTHON_CMD}${RESET}"

# Step 3: Configure Directories
INSTALL_DIR="$HOME/.discord-webhook-sender"
mkdir -p "$INSTALL_DIR"

# Smart BIN directory detection
if [ -n "$PREFIX" ] && [ -d "$PREFIX/bin" ]; then
    # Native Termux prefix bin
    BIN_DIR="$PREFIX/bin"
elif [ -w "/usr/local/bin" ] || [ "$EUID" -eq 0 ]; then
    BIN_DIR="/usr/local/bin"
elif command -v sudo &>/dev/null; then
    BIN_DIR="/usr/local/bin"
    USE_SUDO=true
else
    BIN_DIR="$HOME/.local/bin"
    mkdir -p "$BIN_DIR"
fi

run_spinner "Configuring paths and permissions" 1

# Step 4: Download Tool Script
show_progress_bar "Fetching Core Script"
SRC_URL="https://raw.githubusercontent.com/madannxd-jpg/discord-webhook-sender/main/discord_sender.py"

if command -v curl &>/dev/null; then
    curl -sSL "$SRC_URL" -o "$INSTALL_DIR/discord_sender.py"
elif command -v wget &>/dev/null; then
    wget -qO "$INSTALL_DIR/discord_sender.py" "$SRC_URL"
fi

if [ ! -s "$INSTALL_DIR/discord_sender.py" ]; then
    if [ -f "./discord_sender.py" ]; then
        cp "./discord_sender.py" "$INSTALL_DIR/discord_sender.py"
    else
        echo -e "  ${C_RED}✖ Download failed. Please check internet connection.${RESET}"
        exit 1
    fi
fi
chmod +x "$INSTALL_DIR/discord_sender.py"

# Step 5: Install Global Binary Executable
run_spinner "Installing global terminal commands" 1

install_binary() {
    local cmd_name="$1"
    local dest_path="$BIN_DIR/$cmd_name"
    
    if [ "$USE_SUDO" = true ]; then
        sudo bash -c "cat << 'EOF' > '$dest_path'
#!/usr/bin/env bash
if command -v python3 >/dev/null 2>&1; then
    exec python3 \"\$HOME/.discord-webhook-sender/discord_sender.py\" \"\$@\"
else
    exec python \"\$HOME/.discord-webhook-sender/discord_sender.py\" \"\$@\"
fi
EOF
chmod +x '$dest_path'
"
    else
        cat << 'EOF' > "$dest_path"
#!/usr/bin/env bash
if command -v python3 >/dev/null 2>&1; then
    exec python3 "$HOME/.discord-webhook-sender/discord_sender.py" "$@"
else
    exec python "$HOME/.discord-webhook-sender/discord_sender.py" "$@"
fi
EOF
        chmod +x "$dest_path"
    fi
}

install_binary "discord-sender"
install_binary "webhook-sender"

# Setup aliases in Shell profiles for fallback
for RC in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.bash_profile" "$HOME/.profile"; do
    if [ -f "$RC" ]; then
        if ! grep -q "discord-sender" "$RC"; then
            echo "export PATH=\"\$PATH:$BIN_DIR\"" >> "$RC"
            echo "alias discord-sender=\"$PYTHON_CMD $INSTALL_DIR/discord_sender.py\"" >> "$RC"
            echo "alias webhook-sender=\"$PYTHON_CMD $INSTALL_DIR/discord_sender.py\"" >> "$RC"
        fi
    fi
done

# Step 6: Completion Screen
echo -e "\n${C_DARK}${DIV_LINE}${RESET}"
echo -e "${BOLD}${C_GREEN}  🎉 INSTALLATION SUCCESSFUL! 🎉${RESET}"
echo -e "${C_DARK}${DIV_LINE}${RESET}"
echo -e "  ${C_CYAN}Installed at   :${RESET} ${C_WHITE}$INSTALL_DIR/discord_sender.py${RESET}"
echo -e "  ${C_CYAN}Terminal Command:${RESET} ${BOLD}${C_YELLOW}discord-sender${RESET}"
echo -e "${C_DARK}${DIV_LINE}${RESET}\n"

echo -e "${BOLD}${C_CYAN}To run right now, type:${RESET} ${BOLD}${C_GREEN}discord-sender${RESET}\n"

# Launch prompt
RUN_NOW="n"
if [ -t 0 ] || [ -c /dev/tty ]; then
    printf "${BOLD}${C_MAGENTA}» Launch tool right now? (y/n) [n]: ${RESET}"
    read -t 10 -r RUN_NOW < /dev/tty 2>/dev/null || RUN_NOW="n"
fi

if [[ "$RUN_NOW" =~ ^[Yy]$ ]]; then
    $PYTHON_CMD "$INSTALL_DIR/discord_sender.py"
fi
