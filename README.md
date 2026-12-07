# EduTrack — Dar-e-Arqam School Management System

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![UI: CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-00897B.svg)](https://customtkinter.tomschimansky.com/)
[![Persistence: SQLite](https://img.shields.io/badge/Persistence-SQLite3-1565C0.svg)](https://www.sqlite.org/)

**EduTrack** is a standalone, offline-first institutional school management desktop application developed for **Dar-e-Arqam School**. Built with **CustomTkinter** and backed by a local **SQLite** persistence engine, EduTrack delivers a cohesive, role-based experience for school administrators, subject teachers, and student guardians.

---

## Key Features

- **Role-Based Portals**:
  - 🛡 **Administrator**: Institutional dashboard, student registry, faculty directory, classroom management, marks audit, analytics reports, and system settings.
  - 📚 **Teacher**: Daily class attendance marking with instant undo, exam mark entry with automatic grading curves, and personal timetable.
  - 👨‍👩‍👧 **Parent / Guardian**: Child attendance overview, term gradebook, class timetable, and direct school helpdesk communications.
- **14 Fully-Functional Screens**:
  - `login`, `dashboard`, `parent_dashboard`, `students`, `teachers`, `classes`, `attendance`, `marks`, `timetable`, `reports`, `onboarding`, `settings`, `profile`, `help`.
- **WCAG 2.1 AA Compliant Design**:
  - High-contrast Blue & White theme (`#1565C0` brand blue, `#1E3A5F` navy sidebar, certified > 4.5:1 text contrast).
  - Density toggle (`Comfortable` vs `Compact`) and high-contrast accessibility support.
- **Robust Multi-State Architecture (`StateView`)**:
  - Built-in multi-state handling (`Content`, `Empty`, `Loading`, `Error`, `Offline`) across all module screens.
- **Data Safety & Pre-Launch Backups**:
  - Automatic SQLite schema creation and baseline seed population on first run.
  - Timestamped pre-launch database backups (`edutrack_backup_YYYYMMDD_HHMMSS.db`) retained in a dedicated backups directory.
  - Rotating structured file logging (`edutrack.log`) with automatic size limits.
- **Standalone Desktop Packaging**:
  - PyInstaller configuration producing standalone, windowed (no console window) executables for Linux, Windows, and macOS.

---

## Architecture & Directory Structure

```text
AHCI-Project/
├── app/
│   ├── components/       # Reusable UI widgets (cards, sidebar, topbar, tables, toast, state_view)
│   ├── data/             # Demo fixtures and sample data
│   │   ├── demo_fixtures.py  # Isolated mock credentials (DEMO_MODE)
│   │   └── sample_data.py    # Baseline institutional entities
│   ├── db/               # SQLite persistence & path engine
│   │   ├── database.py   # DatabaseManager CRUD & schema lifecycle
│   │   └── paths.py      # Cross-platform user app-data path resolver (platformdirs)
│   ├── screens/          # 14 Role-scoped screen implementations
│   ├── config.py         # Global theme constants, colors, fonts, and flags (DEMO_MODE)
│   └── state.py          # Central application state singleton
├── assets/               # App icons and the bundled Inter font (assets/fonts, SIL Open Font License)
├── tests/                # Automated headless smoke test suite
│   └── test_smoke.py
├── build.sh              # Linux / macOS standalone build script
├── build.bat             # Windows standalone build script
├── conftest.py           # Pytest root configuration
├── EduTrack.spec         # PyInstaller packaging specification
├── main.py               # Main application entry point & Tkinter window lifecycle
├── requirements.txt      # Exact pinned runtime dependencies
├── requirements-dev.txt  # Exact pinned build and test dependencies
└── run.sh                # Local source execution script
```

---

## Runtime Data Storage Locations

EduTrack adheres to standard OS filesystem conventions using `platformdirs`. The database and runtime logs are stored in user-writable application directories, ensuring that standalone packaged binaries operate without permission issues:

| Platform | Database Path (`edutrack.db`) | Backups Directory | Application Logs |
| :--- | :--- | :--- | :--- |
| **Linux** | `~/.local/share/EduTrack/edutrack.db` | `~/.local/share/EduTrack/backups/` | `~/.local/state/EduTrack/log/edutrack.log` |
| **Windows** | `%LOCALAPPDATA%\Dar-e-Arqam\EduTrack\edutrack.db` | `%LOCALAPPDATA%\Dar-e-Arqam\EduTrack\backups\` | `%LOCALAPPDATA%\Dar-e-Arqam\EduTrack\Logs\edutrack.log` |
| **macOS** | `~/Library/Application Support/EduTrack/edutrack.db` | `~/Library/Application Support/EduTrack/backups/` | `~/Library/Logs/EduTrack/edutrack.log` |

---

## Installation & Running from Source

### Prerequisites
- Python **3.10** or higher
- Tkinter installed on your system (e.g. `sudo apt-get install python3-tk` on Debian/Ubuntu)

### 1. Clone & Set Up Virtual Environment

```bash
# Clone repository
git clone https://github.com/F240807/AHCI_Final_Project.git
cd AHCI_Final_Project

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install runtime dependencies
pip install -r requirements.txt
```

### 2. Launch Application

```bash
# Using the launcher script (Linux / macOS)
chmod +x run.sh
./run.sh

# Or directly with Python
python main.py
```

---

## Building Standalone Executables

EduTrack can be packaged into a self-contained desktop application that runs without requiring Python pre-installed on the host machine.

### Linux / macOS

```bash
# Make build script executable and run
chmod +x build.sh
./build.sh
```
The packaged binary lands at:
```text
dist/EduTrack/EduTrack
```

### Windows

Open Command Prompt or PowerShell in the repository directory and run:
```cmd
build.bat
```
The packaged binary lands at:
```text
dist\EduTrack\EduTrack.exe
```

---

## Security & Demo Mode Configuration

In `app/config.py`, the `DEMO_MODE` flag controls demo fixtures:

```python
# app/config.py
DEMO_MODE = True  # Set to False for production deployment
```

- **When `DEMO_MODE = True` (Default)**:
  - Selecting a role on the Sign In screen pre-fills that role's demo username and password.
  - Pre-filled sample accounts are loaded from `app/data/demo_fixtures.py`.
- **When `DEMO_MODE = False` (Production)**:
  - Form fields remain blank.
  - User authentication strictly verifies credentials against the local SQLite `users` table.

### Default Demo Credentials (Demo Mode Only)
- **Administrator**: Username: `admin` | Password: `admin123`
- **Teacher**: Username: `teacher` | Password: `teacher123`
- **Parent**: Username: `parent` | Password: `parent123`

---

## Phase 4 — Figma Alignment

The app follows the Phase 4 hi-fi Figma file (`Hi-Fi` page: Login + Admin / Teacher / Parent frames).
See [docs/FIGMA_VS_APP.md](docs/FIGMA_VS_APP.md) for the screen-by-screen comparison and every
remaining difference with its reason.

**Typography:** the Figma design uses **Inter**. The font ships with the app in `assets/fonts/`
(SIL Open Font License, see `assets/fonts/LICENSE.txt`) and is registered at start-up, so text looks the
same on every machine. Sizes follow the Figma ramp (11 / 12 / 14 / 16 / 18 / 20 / 30 / 36 px).

### Navigation per role (matches the Figma sidebars)

| Role | Sidebar items |
| :--- | :--- |
| Administrator | Dashboard · Students · Teachers · Classes · Marks & Performance · System Settings · My Profile |
| Teacher | Dashboard · Mark Attendance · Enter Marks · My Timetable · My Profile · System Settings |
| Parent | Child Overview · Attendance Record · Marks & Gradebook · Class Timetable · Guardian Profile · System Settings |

### Showing empty, loading, error and offline states (demo / viva)

Every module screen supports the Section 5 states. They are not part of the Figma layout, so they are
switched from the keyboard instead of an on-screen bar:

| Shortcut | State |
| :--- | :--- |
| `Ctrl+1` | Normal content |
| `Ctrl+2` | Empty state |
| `Ctrl+3` | Loading state |
| `Ctrl+4` | Error state (with *Try Again*) |
| `Ctrl+5` | Offline state |

Real validation errors also appear on their own, e.g. a wrong password on Sign In, or out-of-range marks on Enter Marks.

### Extra pages and dialogs from the hi-fi PDF

| Where | What opens | PDF page |
| :--- | :--- | :--- |
| Admin dashboard → **Class Timetable** | Class timetable page (read-only weekly grid, class picker) | 42 |
| Admin dashboard → **Full Matrix ↗** | Attendance matrix (today's register status per class, empty state) | 43 |
| Teacher dashboard → **Class Reports** | Class report (average, highest, below 50%, score table) | 44 |
| Sign-in screen → press **F2** | App-wide state previews (review only, not in the app navigation) | 45 + 25–30 |
| Students → + Add Student / View / Edit / Del | Add → Check details → Review → Student added; Student details → Edit → Saved; Remove? | 31, 38–40, 51–53 |
| Teachers → + Add Teacher / Edit / Del | Add teacher → Teacher added; Remove teacher? | 32, 41 |
| Classes → + Add Class Section | Add class section → Class section added | 49–50 |
| Parent dashboard → Request Leave / Message Teacher | Request leave → Submitted; Message teacher → Sent | 54–57 |
| Mark Attendance → Save attendance | Save attendance? → Attendance saved; No students to mark | 58–60 |
| Enter Marks → Save Marks | Save marks? → Marks saved (scores checked 0–total) | 62–63 |
| Reports → filters with no results | No matching records → Back to filters | 64 |
| Sidebar → Logout Session | Sign out? | 65 |

All dialogs use one component, `app/components/dialog.py`, so they share the Figma look
(role overline, title, note box, outlined + filled buttons) and plain-language field errors.

### Who built what

| Member (Roll No.) | Contribution |
| :--- | :--- |
| _Name (XXXX)_ | _e.g. Figma design system & Admin screens_ |
| _Name (XXXX)_ | _e.g. Teacher flows (attendance, marks) in app_ |
| _Name (XXXX)_ | _e.g. Parent portal, SQLite back end, README & demo video_ |

---

## Automated Testing

EduTrack includes a headless test suite that validates core imports, path resolution, database schema creation, pre-launch backups, and CRUD operations without opening a GUI window:

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run pytest smoke tests
pytest -v
```

---

## License

This project is licensed under the [MIT License](LICENSE) — see the LICENSE file for details.
