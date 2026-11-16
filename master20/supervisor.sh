#!/bin/bash

###############################################################################
# MARIE GATEWAY SUPERVISOR
# Zentrale Kontrolle: Start, Stop, Restart, Status, Logs
###############################################################################

MASTER_DIR="$HOME/master20"
SCRIPTS_DIR="$MASTER_DIR/scripts"
LOGS_DIR="$MASTER_DIR/logs"
PID_FILE="$MASTER_DIR/tmp/supervisor.pid"

# Farben für Output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ─────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

log_error() {
    echo -e "${RED}[✗]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

check_port() {
    local port=$1
    if netstat -tuln 2>/dev/null | grep -q ":$port "; then
        return 0  # Port is open
    fi
    return 1  # Port is closed
}

# ─────────────────────────────────────────────────────────────────
# COMMANDS
# ─────────────────────────────────────────────────────────────────

cmd_start() {
    log_info "Starting Marie Gateway System..."
    
    if [ -f "$PID_FILE" ]; then
        OLD_PID=$(cat "$PID_FILE")
        if ps -p $OLD_PID > /dev/null 2>&1; then
            log_warning "System already running (PID: $OLD_PID)"
            return 1
        fi
    fi
    
    mkdir -p "$MASTER_DIR/tmp"
    
    # Start Backend Runtime
    log_info "  → marie_gateway.py (Port 8000)..."
    nohup python3 "$SCRIPTS_DIR/marie_gateway.py" > "$LOGS_DIR/marie_gateway.log" 2>&1 &
    GATEWAY_PID=$!
    sleep 2
    
    if check_port 8000; then
        log_success "Gateway running on port 8000"
    else
        log_error "Gateway failed to start"
        return 1
    fi
    
    # Start WebSocket Bridge
    log_info "  → websocket_bridge.py (Port 8001)..."
    nohup python3 "$SCRIPTS_DIR/websocket_bridge.py" > "$LOGS_DIR/websocket_bridge.log" 2>&1 &
    WS_PID=$!
    sleep 2
    
    if check_port 8001; then
        log_success "WebSocket Bridge running on port 8001"
    else
        log_error "WebSocket Bridge failed to start"
        return 1
    fi
    
    # Start Clipboard Watch
    log_info "  → clipboard_watch.sh..."
    nohup bash "$SCRIPTS_DIR/clipboard_watch.sh" > "$LOGS_DIR/clipboard_watch.log" 2>&1 &
    CLIPBOARD_PID=$!
    sleep 1
    
    log_success "Clipboard Watch started"
    
    # Save Main PID
    echo $GATEWAY_PID > "$PID_FILE"
    
    log_success "Marie Gateway System started successfully"
    cmd_status
}

cmd_stop() {
    log_info "Stopping Marie Gateway System..."
    
    # Kill all related processes
    pkill -f "python3.*marie_gateway" || true
    pkill -f "python3.*websocket_bridge" || true
    pkill -f "bash.*clipboard_watch" || true
    
    rm -f "$PID_FILE"
    
    sleep 1
    log_success "System stopped"
    cmd_status
}

cmd_restart() {
    log_info "Restarting Marie Gateway System..."
    cmd_stop
    sleep 2
    cmd_start
}

cmd_status() {
    log_info "System Status:"
    echo ""
    
    # Check Gateway
    if check_port 8000; then
        log_success "Gateway (Port 8000): RUNNING"
    else
        log_error "Gateway (Port 8000): STOPPED"
    fi
    
    # Check WebSocket
    if check_port 8001; then
        log_success "WebSocket (Port 8001): RUNNING"
    else
        log_error "WebSocket (Port 8001): STOPPED"
    fi
    
    # Check Clipboard Watch
    if pgrep -f "bash.*clipboard_watch" > /dev/null; then
        log_success "Clipboard Watch: RUNNING"
    else
        log_error "Clipboard Watch: STOPPED"
    fi
    
    echo ""
    log_info "Active Processes:"
    ps aux | grep -E "(marie_gateway|websocket_bridge|clipboard_watch)" | grep -v grep || echo "  (none)"
    
    echo ""
    log_info "Open Ports:"
    netstat -tuln 2>/dev/null | grep -E ":8000|:8001" || echo "  (none)"
}

cmd_logs() {
    local service="${1:-all}"
    
    case "$service" in
        gateway)
            log_info "Gateway Logs:"
            tail -f "$LOGS_DIR/marie_gateway.log"
            ;;
        websocket)
            log_info "WebSocket Logs:"
            tail -f "$LOGS_DIR/websocket_bridge.log"
            ;;
        clipboard)
            log_info "Clipboard Watch Logs:"
            tail -f "$LOGS_DIR/clipboard_watch.log"
            ;;
        all)
            log_info "All Logs (mix):"
            tail -f "$LOGS_DIR"/*.log
            ;;
        *)
            log_error "Unknown service: $service"
            echo "Available: gateway, websocket, clipboard, all"
            return 1
            ;;
    esac
}

cmd_test() {
    log_info "Testing Marie Gateway System..."
    
    # Test Gateway Health
    log_info "Testing Gateway (Port 8000)..."
    HEALTH=$(curl -s http://localhost:8000/health)
    if echo "$HEALTH" | grep -q "alive"; then
        log_success "Gateway: OK"
    else
        log_error "Gateway: FAILED"
        echo "Response: $HEALTH"
        return 1
    fi
    
    # Test Input Endpoint
    log_info "Testing Input Endpoint..."
    RESPONSE=$(curl -s -X POST http://localhost:8000/input \
        -H "Content-Type: application/json" \
        -d '{"source":"test","text":"test input"}')
    
    if echo "$RESPONSE" | grep -q "echo1"; then
        log_success "Input: OK"
    else
        log_error "Input: FAILED"
        echo "Response: $RESPONSE"
        return 1
    fi
    
    # Test WebSocket (basic)
    log_info "Testing WebSocket (Port 8001)..."
    if check_port 8001; then
        log_success "WebSocket: OK"
    else
        log_error "WebSocket: FAILED"
        return 1
    fi
    
    log_success "All tests passed!"
}

cmd_help() {
    cat << 'EOF'
╔════════════════════════════════════════════════════════════════╗
║           MARIE GATEWAY SUPERVISOR - Commands                 ║
╚════════════════════════════════════════════════════════════════╝

Commands:
  start          Start the Marie Gateway System
  stop           Stop the Marie Gateway System
  restart        Restart the Marie Gateway System
  status         Show system status
  logs [svc]     Show logs (gateway|websocket|clipboard|all)
  test           Run system tests
  help           Show this help message

Examples:
  supervisor.sh start
  supervisor.sh status
  supervisor.sh logs gateway
  supervisor.sh logs all

Config:
  Master Dir: $MASTER_DIR
  Scripts:   $SCRIPTS_DIR
  Logs:      $LOGS_DIR

Ports:
  Gateway:   8000
  WebSocket: 8001

EOF
}

# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────

case "${1:-help}" in
    start)
        cmd_start
        ;;
    stop)
        cmd_stop
        ;;
    restart)
        cmd_restart
        ;;
    status)
        cmd_status
        ;;
    logs)
        cmd_logs "${2:-all}"
        ;;
    test)
        cmd_test
        ;;
    help|--help|-h)
        cmd_help
        ;;
    *)
        log_error "Unknown command: $1"
        echo ""
        cmd_help
        exit 1
        ;;
esac
