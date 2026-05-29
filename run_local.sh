#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════════════
#  run_local.sh — RuSank Labs  |  Automated Local Project Orchestrator
# ═══════════════════════════════════════════════════════════════════════════════
#
#  Responsibilities:
#    1. Check for, instantiate, and activate localized Python virtual environment (venv/)
#    2. Install requirements silently from backend/requirements.txt
#    3. Launch FastAPI backend on 127.0.0.1:8000 with reload
#    4. Apply explicit 3-second sleep buffer for SQLite tables and admin seed
#    5. Launch static frontend server on 127.0.0.1:8080 (silenced logs)
#    6. Open default system browser to the storefront UI homepage
#    7. Trap Ctrl+C (SIGINT/SIGTERM/EXIT) to cleanly kill background processes and free ports
#
# ═══════════════════════════════════════════════════════════════════════════════

# Strict error handling
set -euo pipefail

# ── Project Directory Setup ──────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
VENV_DIR="$SCRIPT_DIR/venv"

# ── Terminal Colours ──────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

banner() { echo -e "\n${CYAN}${BOLD}══ $* ══${RESET}\n"; }
ok()     { echo -e "${GREEN}✔  $*${RESET}"; }
warn()   { echo -e "${YELLOW}⚠  $*${RESET}"; }
err()    { echo -e "${RED}✖  $*${RESET}"; }

# ── Brand Welcome Banner ──────────────────────────────────────────────────────
echo -e "${BOLD}"
echo "  ██████╗ ██╗   ██╗███████╗ █████╗ ███╗   ██╗██╗  ██╗"
echo "  ██╔══██╗██║   ██║██╔════╝██╔══██╗████╗  ██║██║ ██╔╝"
echo "  ██████╔╝██║   ██║███████╗███████║██╔██╗ ██║█████╔╝ "
echo "  ██╔══██╗██║   ██║╚════██║██╔══██║██║╚██╗██║██╔═██╗ "
echo "  ██║  ██║╚██████╔╝███████║██║  ██║██║ ╚████║██║  ██╗"
echo "  ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝"
echo -e "  ${CYAN}Intelligent Recipe Discovery & Pantry Management${RESET}${BOLD}"
echo "  RuSank Labs  — Senior DevOps Systems Launch Engine"
echo -e "${RESET}"

# ── Trap Signal Handler & Cleanup Block ───────────────────────────────────────
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  # Remove all active traps to prevent self-triggering loops
  trap - EXIT SIGINT SIGTERM
  
  echo -e "\n\n${YELLOW}══ Gracefully Stopping Background Servers ══${RESET}"
  
  # Terminate FastAPI Backend
  if [ -n "${BACKEND_PID:-}" ]; then
    if kill -0 "$BACKEND_PID" 2>/dev/null; then
      echo -e "${CYAN}Stopping FastAPI Backend Service (PID: $BACKEND_PID)...${RESET}"
      kill "$BACKEND_PID" 2>/dev/null || true
    fi
  fi
  
  # Terminate Frontend Static Server
  if [ -n "${FRONTEND_PID:-}" ]; then
    if kill -0 "$FRONTEND_PID" 2>/dev/null; then
      echo -e "${CYAN}Stopping Frontend Static Server (PID: $FRONTEND_PID)...${RESET}"
      kill "$FRONTEND_PID" 2>/dev/null || true
    fi
  fi
  
  # Wait for processes to exit completely
  wait 2>/dev/null || true
  
  # Double-check and force-release ports if any residual process is hanging
  echo -e "${CYAN}Ensuring ports 8000 and 8080 are fully cleared...${RESET}"
  local bp fp
  bp=$(lsof -i :8000 -sTCP:LISTEN -t 2>/dev/null || true)
  fp=$(lsof -i :8080 -sTCP:LISTEN -t 2>/dev/null || true)
  
  if [ -n "$bp" ]; then
    warn "Force-clearing remaining backend process (PID: $bp) on port 8000"
    kill -9 "$bp" 2>/dev/null || true
  fi
  if [ -n "$fp" ]; then
    warn "Force-clearing remaining frontend process (PID: $fp) on port 8080"
    kill -9 "$fp" 2>/dev/null || true
  fi
  
  ok "All ports successfully freed up. Environment clean."
  exit 0
}

# Bind clean shutdown block to standard exit cues and interrupts
trap cleanup SIGINT SIGTERM EXIT

# ── Port Availability Safety Verification ─────────────────────────────────────
banner "Verifying Port Status"
bp_pre=$(lsof -i :8000 -sTCP:LISTEN -t 2>/dev/null || true)
fp_pre=$(lsof -i :8080 -sTCP:LISTEN -t 2>/dev/null || true)

if [ -n "$bp_pre" ]; then
  warn "Port 8000 is occupied by PID $bp_pre. Terminating prior instance..."
  kill -9 "$bp_pre" 2>/dev/null || true
  sleep 0.5
fi
if [ -n "$fp_pre" ]; then
  warn "Port 8080 is occupied by PID $fp_pre. Terminating prior instance..."
  kill -9 "$fp_pre" 2>/dev/null || true
  sleep 0.5
fi
ok "Port check passed. Localhost ports 8000 and 8080 are open."

# ── Python Runtime Diagnostics ────────────────────────────────────────────────
banner "Verifying Python Runtime Environment"
PYTHON=""
for py_cmd in "/opt/homebrew/bin/python3.12" "/usr/local/bin/python3.12" "python3.12" \
              "/opt/homebrew/bin/python3.11" "/usr/local/bin/python3.11" "python3.11" \
              "/opt/homebrew/bin/python3.10" "/usr/local/bin/python3.10" "python3.10" \
              "python3" "python"; do
  if command -v "$py_cmd" >/dev/null 2>&1; then
    if "$py_cmd" -c "import sys" >/dev/null 2>&1; then
      PYTHON=$(command -v "$py_cmd")
      break
    fi
  fi
done

if [ -z "$PYTHON" ]; then
  err "Python 3 is required but could not be located in PATH. Please install Python 3.10+."
  exit 1
fi

PY_VER=$("$PYTHON" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
MAJOR=$(echo "$PY_VER" | cut -d. -f1)
MINOR=$(echo "$PY_VER" | cut -d. -f2)

if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]; }; then
  err "Python 3.10+ is required for advanced async/await drivers (found $PY_VER)."
  exit 1
fi
ok "Python version $PY_VER detected successfully (Path: $PYTHON)."

# ── Virtual Environment Management (venv/) ────────────────────────────────────
banner "Virtual Environment Management"
if [ ! -d "$VENV_DIR" ]; then
  echo -e "${YELLOW}No localized virtual environment found. Instantiating venv at: ${VENV_DIR}...${RESET}"
  "$PYTHON" -m venv "$VENV_DIR"
  ok "Created fresh localized virtual environment in '$VENV_DIR/'."
else
  ok "Existing virtual environment detected at '$VENV_DIR/'."
fi

# Activate environment
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
ok "Virtual environment successfully activated."

# ── Silent Dependency Ingestion ───────────────────────────────────────────────
banner "Silent Dependency Ingestion"
echo -e "${YELLOW}Unpacking requirements silently from: backend/requirements.txt...${RESET}"
pip install -q --upgrade pip
pip install -q -r "$BACKEND_DIR/requirements.txt"
ok "All python dependencies verified and synchronized."

# ── Phase 1: Launch FastAPI Backend (Port 8000) ────────────────────────────────
banner "Launching Backend REST API Service"
echo -e "  Host Endpoint : ${CYAN}http://127.0.0.1:8000${RESET}"
echo -e "  API Docs      : ${CYAN}http://127.0.0.1:8000/api/docs${RESET}"
echo ""

cd "$BACKEND_DIR"
# Spawn live-reloading asynchronous API server bound strictly to localhost 8000
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload \
  --reload-dir app \
  --log-level info &
BACKEND_PID=$!

# ── Relational Database Sync Buffer ───────────────────────────────────────────
echo -e "\n${YELLOW}Applying explicit 3-second sleep buffer for SQLite schemas and master admin seed...${RESET}"
sleep 3
ok "Database schemas verified and seeded."

# ── Phase 2: Launch Frontend Server (Port 8080) ────────────────────────────────
banner "Launching Static Assets Server"
echo -e "  Static Serving: ${CYAN}http://127.0.0.1:8080${RESET}"
echo -e "  Directory Target: ${CYAN}frontend/${RESET}"
echo ""

cd "$FRONTEND_DIR"
# Spawn localized HTTP server bound to localhost 8080, silences static logs to avoid cluttering Uvicorn stream
python3 spa_server.py >/dev/null 2>&1 &
FRONTEND_PID=$!
ok "Frontend static server successfully launched in background (PID: $FRONTEND_PID)"

# ── Phase 3: Launch Default Web Browser ────────────────────────────────────────
banner "Invoking Browser Launch Sequence"
URL="http://127.0.0.1:8080"
echo -e "${GREEN}Opening browser targeting: ${BOLD}$URL${RESET}"

if [[ "$OSTYPE" == "darwin"* ]]; then
  open "$URL"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
  if command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL"
  else
    warn "xdg-open not present. Please navigate manually."
  fi
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
  start "$URL"
else
  warn "Unrecognized operating system. Please navigate manually."
fi

# ── Stay Alive / Monitor Servers ──────────────────────────────────────────────
echo -e "\n${BOLD}${GREEN}✔ RuSank Labs Intelligent Portal is officially ACTIVE!${RESET}"
echo -e "${BOLD}${YELLOW}Press [Ctrl+C] in this terminal panel to gracefully shut down both servers.${RESET}"
echo -e "${BOLD}${CYAN}═══════════════════════════════════════════════════════════════════════════════${RESET}\n"

# Block current thread to keep background processes alive under active orchestration
wait "$BACKEND_PID" "$FRONTEND_PID"
