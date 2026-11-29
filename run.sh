#!/usr/bin/env bash
# EduTrack Launcher Script
set -e
cd "$(dirname "$0")"

SCRIPT_DIR="$(pwd)"
if [ -d "$SCRIPT_DIR/dist/EduTrack/_internal" ]; then
    export LD_LIBRARY_PATH="$SCRIPT_DIR/dist/EduTrack/_internal:${LD_LIBRARY_PATH:-}"
    export TCL_LIBRARY="$SCRIPT_DIR/dist/EduTrack/_internal/tcl8.6"
    export TK_LIBRARY="$SCRIPT_DIR/dist/EduTrack/_internal/tk8.6"
elif [ -d "$SCRIPT_DIR/conda_env/lib" ]; then
    export LD_LIBRARY_PATH="$SCRIPT_DIR/conda_env/lib:${LD_LIBRARY_PATH:-}"
    export TCL_LIBRARY="$SCRIPT_DIR/conda_env/lib/tcl8.6"
    export TK_LIBRARY="$SCRIPT_DIR/conda_env/lib/tk8.6"
elif [ -d "$HOME/.local/opt/arch_tk/usr/lib" ]; then
    export LD_LIBRARY_PATH="$HOME/.local/opt/arch_tk/usr/lib:${LD_LIBRARY_PATH:-}"
    export TCL_LIBRARY="$HOME/.local/opt/arch_tk/usr/lib/tcl8.6"
    export TK_LIBRARY="$HOME/.local/opt/arch_tk/usr/lib/tk8.6"
fi

# Execute EduTrack using the virtual environment
exec .venv/bin/python main.py "$@"
