"""
main.py
EduTrack – Dar-e-Arqam School Management System (AHCI Phase 1 Alignment Edition)
Entry point. Manages the main window, navigation, role transitions, and screen lifecycle.
"""

import os
import sys

# ── Ensure native Tkinter/Tcl libraries and antialiased fonts are available on Linux ──
_tk_lib_dir = os.path.expanduser("~/.local/opt/arch_tk/usr/lib")
if os.path.exists(_tk_lib_dir):
    os.environ.setdefault("TCL_LIBRARY", os.path.expanduser("~/.local/opt/arch_tk/usr/lib/tcl8.6"))
    os.environ.setdefault("TK_LIBRARY", os.path.expanduser("~/.local/opt/arch_tk/usr/lib/tk8.6"))
    _current_ld = os.environ.get("LD_LIBRARY_PATH", "")
    if _tk_lib_dir not in _current_ld.split(":"):
        os.environ["LD_LIBRARY_PATH"] = f"{_tk_lib_dir}:{_current_ld}".strip(":")
        os.execv(sys.executable, [sys.executable] + sys.argv)

import customtkinter as ctk
from app.config import (
    APP_NAME, SCHOOL_NAME, WINDOW_SIZE, WINDOW_MIN_SIZE,
    Colors, Fonts, NAV_ITEMS, DEMO_USERS, ICON_ICO_PATH, ICON_PNG_PATH,
    ROLE_ADMIN, ROLE_TEACHER, ROLE_PARENT,
)
from app.state import AppState
from app.components.sidebar import Sidebar
from app.components.topbar  import TopBar
from app.components.toast   import ToastManager
from app.components.state_view import STATE_SHORTCUTS
from app.components.dialog import confirm_dialog

# ── Screen imports (14 Real Screens) ──────────────────────────────────────────
from app.screens.login            import LoginScreen
from app.screens.dashboard        import DashboardScreen
from app.screens.parent_dashboard import ParentDashboardScreen
from app.screens.students         import StudentsScreen
from app.screens.teachers         import TeachersScreen
from app.screens.classes          import ClassesScreen
from app.screens.attendance       import AttendanceScreen
from app.screens.marks            import MarksScreen
from app.screens.timetable        import TimetableScreen
from app.screens.reports          import ReportsScreen
from app.screens.onboarding       import OnboardingScreen
from app.screens.settings         import SettingsScreen
from app.screens.profile          import ProfileScreen
from app.screens.help             import HelpScreen
from app.screens.class_views      import ClassTimetableScreen, AttendanceMatrixScreen, ClassReportScreen
from app.screens.state_previews   import StatePreviewScreen
from datetime import date as _date

SCREEN_MAP = {
    "dashboard":        DashboardScreen,
    "parent_dashboard": ParentDashboardScreen,
    "students":         StudentsScreen,
    "teachers":         TeachersScreen,
    "classes":          ClassesScreen,
    "attendance":       AttendanceScreen,
    "marks":            MarksScreen,
    "timetable":        TimetableScreen,
    "reports":          ReportsScreen,
    "onboarding":       OnboardingScreen,
    "settings":         SettingsScreen,
    "profile":          ProfileScreen,
    "help":             HelpScreen,
    # Drill-down pages (Figma PDF p42–44) – reached from dashboard shortcuts, not the sidebar
    "class_timetable":  ClassTimetableScreen,
    "attendance_matrix": AttendanceMatrixScreen,
    "class_report":     ClassReportScreen,
}

# Drill-down pages keep their parent item highlighted in the sidebar (as in Figma).
SIDEBAR_PARENT = {
    "class_timetable":   "dashboard",
    "attendance_matrix": "dashboard",
    "class_report":      "dashboard",
}

SCREEN_TITLES = {
    # (title, subtitle) shown in the top bar – copy taken from the Phase 4 Figma frames.
    "dashboard":        ("Institutional Dashboard",  "Overview, KPIs, and quick shortcuts"),
    "parent_dashboard": ("Parent & Guardian Portal", "Real-time child academic tracking & communications"),
    "students":         ("Student Management",       "Admin  /  Students Registry"),
    "teachers":         ("Teacher Management",       "Admin  /  Faculty Directory"),
    "classes":          ("Classes & Sections",       "Admin  /  Academic Classrooms"),
    "attendance":       ("Attendance Registry",      "Real-time presence tracking and bulk class operations"),
    "marks":            ("Performance & Marks",      "Examination scores, grading curves, and term report cards"),
    "timetable":        ("Timetable Matrix",         "Weekly educational period schedule and conflict matrix"),
    "reports":          ("Reports & Analytics",      ""),
    "onboarding":       ("Interactive System Tour",  "Step-by-step feature walkthrough and quick-start guide"),
    "settings":         ("System & Accessibility",   "School settings, display preferences, and synchronization"),
    "profile":          ("My Account & Profile",     "Personal details, contact information, and account security"),
    "help":             ("Helpdesk & User Guidance", "Interactive documentation, accessibility cheat sheets, and technical support"),
    "class_timetable":  ("Class timetable",          "Weekly period schedule \u00b7 Dar-e-Arqam School"),
    "attendance_matrix": ("Attendance matrix",       f"Class attendance summary \u00b7 {_date.today().day} {_date.today():%B %Y}"),
    "class_report":     ("Class report",             "Class results by subject and assessment"),
}

# Role-specific top-bar copy where the Figma frames differ per role.
ROLE_SCREEN_TITLES = {
    (ROLE_TEACHER, "settings"): ("Preferences & Accessibility", "Personal display preferences and classroom details"),
    (ROLE_PARENT,  "settings"): ("Preferences & Accessibility", "Personal display preferences and your child\u2019s school details"),
}


class EduTrackApp(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self._state        = AppState()
        self._sidebar      = None
        self._topbar       = None
        self._content      = None
        self._main_layout  = None
        self._current_screen_widget = None

        # ── Window setup ──────────────────────────────────────────────────────
        self.title(f"{APP_NAME} – {SCHOOL_NAME}")
        self.geometry(WINDOW_SIZE)
        self.minsize(*WINDOW_MIN_SIZE)
        self.configure(fg_color=Colors.BG_MAIN)

        # Set appearance
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        # ── Window Icon ───────────────────────────────────────────────────────
        try:
            if os.path.exists(ICON_PNG_PATH):
                from PIL import ImageTk
                self._app_icon_img = ImageTk.PhotoImage(file=ICON_PNG_PATH)
                self.wm_iconphoto(True, self._app_icon_img)
            elif os.path.exists(ICON_ICO_PATH) and sys.platform.startswith("win"):
                self.iconbitmap(ICON_ICO_PATH)
        except Exception:
            pass

        # ── Show login ────────────────────────────────────────────────────────
        self._show_login()

        # ── F2 on the sign-in screen opens the review-only state previews (Figma p45)
        self.bind_all("<F2>", self._show_state_previews)

        # ── Role switch event (from sidebar demo switcher) ────────────────────
        self.bind("<<RoleSwitch>>", self._on_role_switch)

        # ── State demo shortcuts (Ctrl+1 Normal · 2 Empty · 3 Loading · 4 Error · 5 Offline)
        for key, mode in STATE_SHORTCUTS.items():
            self.bind_all(f"<Control-Key-{key}>", lambda e, m=mode: self._switch_screen_state(m))

    # ── Login ─────────────────────────────────────────────────────────────────

    def _show_login(self):
        """Display the login screen (clears everything else)."""
        self._destroy_main_layout()
        self._login_screen = LoginScreen(self, self._on_login_success)
        self._login_screen.pack(fill="both", expand=True)

    def _show_state_previews(self, event=None):
        """F2 on the sign-in screen: review-only page with every recovery / first-use message (Figma p45)."""
        login = getattr(self, "_login_screen", None)
        if self._main_layout is not None or login is None or not login.winfo_exists():
            return
        login.destroy()
        self._previews = StatePreviewScreen(self, on_back=self._close_state_previews)
        self._previews.pack(fill="both", expand=True)

    def _close_state_previews(self):
        if getattr(self, "_previews", None) and self._previews.winfo_exists():
            self._previews.destroy()
        self._show_login()

    def _on_login_success(self, role: str, user_dict: dict):
        """Called by LoginScreen after successful auth."""
        self._state.login(role, user_dict)
        if hasattr(self, "_login_screen") and self._login_screen.winfo_exists():
            self._login_screen.destroy()
        self._build_main_layout()
        initial_screen = "parent_dashboard" if role == ROLE_PARENT else "dashboard"
        self.navigate(initial_screen)
        self.toast(f"Welcome back, {user_dict.get('full_name', 'User')}! Logged in as {role}.", "success")

    # ── Main Layout ───────────────────────────────────────────────────────────

    def _build_main_layout(self):
        """Build sidebar + topbar + content area."""
        self._main_layout = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self._main_layout.pack(fill="both", expand=True)
        self._main_layout.rowconfigure(0, weight=1)
        self._main_layout.columnconfigure(1, weight=1)

        # Sidebar
        self._sidebar = Sidebar(
            self._main_layout,
            state=self._state,
            navigate_fn=self.navigate,
            logout_fn=self._logout,
        )
        self._sidebar.grid(row=0, column=0, sticky="nsew")

        # Right area (topbar + content)
        right = ctk.CTkFrame(self._main_layout, fg_color=Colors.BG_MAIN, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        self._topbar = TopBar(right, state=self._state, navigate_fn=self.navigate, toast_fn=self.toast)
        self._topbar.grid(row=0, column=0, sticky="ew")

        self._content = ctk.CTkFrame(right, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._content.grid(row=1, column=0, sticky="nsew")

    def _destroy_main_layout(self):
        if self._main_layout and self._main_layout.winfo_exists():
            self._main_layout.destroy()
            self._main_layout  = None
            self._sidebar      = None
            self._topbar       = None
            self._content      = None
            self._current_screen_widget = None

    # ── Navigation ────────────────────────────────────────────────────────────

    def navigate(self, screen_key: str):
        """Switch the content area to the given screen."""
        # Handle role-aware default redirect for dashboard
        if screen_key == "dashboard" and self._state.current_role == ROLE_PARENT:
            screen_key = "parent_dashboard"

        # Destroy old screen
        if self._current_screen_widget and self._current_screen_widget.winfo_exists():
            self._current_screen_widget.destroy()

        # Update state
        self._state.previous_screen = self._state.active_screen
        self._state.active_screen   = screen_key

        # Update sidebar active state
        if self._sidebar and self._sidebar.winfo_exists():
            self._sidebar.set_active(SIDEBAR_PARENT.get(screen_key, screen_key))

        # Update topbar title
        if self._topbar and self._topbar.winfo_exists():
            title, subtitle = ROLE_SCREEN_TITLES.get(
                (self._state.current_role, screen_key),
                SCREEN_TITLES.get(screen_key, (screen_key.title(), "")),
            )
            self._topbar.set_page(title, subtitle)

        # Instantiate new screen
        ScreenClass = SCREEN_MAP.get(screen_key)
        if ScreenClass:
            screen = ScreenClass(
                self._content,
                state=self._state,
                navigate_fn=self.navigate,
                toast_fn=self.toast,
            )
            screen.pack(fill="both", expand=True)
            self._current_screen_widget = screen
        else:
            self._show_not_found(screen_key)

    def _show_not_found(self, key: str):
        f = ctk.CTkFrame(self._content, fg_color=Colors.BG_MAIN)
        f.pack(fill="both", expand=True)
        ctk.CTkLabel(f, text=f"Screen '{key}' not found.",
                     font=(Fonts.FAMILY, Fonts.SIZE_2XL),
                     text_color=Colors.TEXT_MUTED).place(relx=0.5, rely=0.5, anchor="center")

    def _switch_screen_state(self, mode: str):
        """Switch the visible screen to a demo state (Empty/Loading/Error/Offline/Normal)."""
        screen = self._current_screen_widget
        if screen is None or not screen.winfo_exists():
            return
        handler = getattr(screen, "_on_state_switch", None)
        if handler is None:
            return
        handler(mode)
        self._state.offline_mode = (mode == "offline")

    # ── Toast ─────────────────────────────────────────────────────────────────

    def toast(self, message: str, kind: str = "success", action_label: str = "", action_fn=None):
        ToastManager.show(self, message, kind, action_label=action_label, action_fn=action_fn)

    # ── Logout ────────────────────────────────────────────────────────────────

    def _logout(self):
        """Figma p65: Sign out? -> back to the sign-in screen."""
        confirm_dialog(
            self, overline="EduTrack", title="Sign out?",
            subtitle="You\u2019ll return to the sign-in screen. Any unsaved changes may be lost.",
            confirm_text="Sign out", on_confirm=self._do_logout,
        )

    def _do_logout(self):
        self._state.logout()
        self._destroy_main_layout()
        self._show_login()
        self.toast("Session terminated. Logged out successfully.", "info")

    # ── Role Switch (demo) ────────────────────────────────────────────────────

    def _on_role_switch(self, event=None):
        """Re-build the entire layout for the new role."""
        self._destroy_main_layout()
        self._build_main_layout()
        initial_screen = "parent_dashboard" if self._state.current_role == ROLE_PARENT else "dashboard"
        self.navigate(initial_screen)
        self.toast(
            f"Switched to {self._state.current_role} view.",
            "info"
        )


# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    app = EduTrackApp()
    app.mainloop()


if __name__ == "__main__":
    main()
