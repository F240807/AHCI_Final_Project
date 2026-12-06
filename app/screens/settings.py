"""
app/screens/settings.py
System Settings & Accessibility Preferences Screen.
Role-aware (Admin / Teacher / Parent) exactly as the three Phase 4 Figma settings frames:
display preferences for everyone, editable school details for Admin, read-only context for others.
Addresses CS3014 Section 6 (Accessibility NFRs) and Section 12 (Digital Inclusion).
"""

import customtkinter as ctk
from app.config import (
    Colors, Fonts, Spacing, ROLE_ADMIN, ROLE_TEACHER, ROLE_PARENT,
)
from app.components.cards import SectionHeader
from app.components.state_view import StateView, StateSwitchDemoBar
from app.db.database import db


class SettingsScreen(ctk.CTkFrame):
    """System preferences, appearance scaling, and accessibility management."""

    def __init__(self, parent, state, navigate_fn, toast_fn):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._state    = state
        self._navigate = navigate_fn
        self._toast    = toast_fn
        self._settings = dict(self._state.settings)
        self._build()

    def _build(self):
        pad = Spacing.XL

        ctk.CTkFrame(self, fg_color="transparent", height=Spacing.SM).pack(fill="x")  # top spacing (Figma: title lives in the top bar)

        self._state_view = StateView(
            self,
            on_retry=lambda: self._on_state_switch("content"),
            on_action=lambda: self._navigate("dashboard"),
        )
        self._state_view.pack(fill="both", expand=True)

        scroll = ctk.CTkScrollableFrame(self._state_view.content_area, fg_color=Colors.BG_MAIN, corner_radius=0)
        scroll.pack(fill="both", expand=True)

        self._render_settings_form(scroll)

    def _on_state_switch(self, mode: str):
        if mode == "content":
            self._state_view.set_state("content")
        elif mode == "empty":
            self._state_view.set_state("empty", title="No Configuration Profiles Found", message="No active settings keys were loaded from the database.", action_text="Load Default Configuration")
        elif mode == "loading":
            self._state_view.set_state("loading", title="Writing System Configuration...", message="Updating local SQLite storage and applying global theme variables.")
        elif mode == "error":
            self._state_view.set_state("error", title="Permission Denied", message="Administrative privileges are required to modify institutional settings.", error_details="ERR_SECURITY_POLICY_VIOLATION (Code 403)")
        elif mode == "offline":
            self._state_view.set_state("offline", title="Offline Settings Mode", message="Settings will be stored in your local configuration mirror.", action_text="Sync with Network")

    # Role-specific copy taken from the three Figma settings frames.
    _COPY = {
        ROLE_ADMIN: (
            "System & Accessibility Settings",
            "Manage school details and your personal display preferences.",
            "Adjust spacing and contrast for your administration workspace.",
        ),
        ROLE_TEACHER: (
            "Teacher Preferences & Accessibility",
            "Adjust your display and review your school and classroom details.",
            "Choose comfortable spacing and contrast for classroom work.",
        ),
        ROLE_PARENT: (
            "Parent Preferences & Accessibility",
            "Adjust your display and review your linked student\u2019s school details.",
            "Adjust spacing and contrast for reading your child\u2019s updates.",
        ),
    }

    def _render_settings_form(self, parent):
        pad  = Spacing.XL
        role = self._state.current_role
        title, subtitle, a11y_sub = self._COPY.get(role, self._COPY[ROLE_ADMIN])

        SectionHeader(parent, title, subtitle).pack(fill="x", padx=pad, pady=(Spacing.LG, Spacing.LG))

        # ── 1. Accessibility & Display Preferences (all roles) ────────────────
        card1 = self._card(parent, "♿  Accessibility & Display Preferences", a11y_sub)
        body1 = card1

        self._density_var = ctk.StringVar(value=self._state.ui_density)
        row = self._row(body1, "Interface Layout Density:")
        ctk.CTkOptionMenu(
            row, values=["Comfortable", "Compact"], variable=self._density_var,
            fg_color=Colors.BG_INPUT, button_color=Colors.PRIMARY, button_hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_PRIMARY,
            width=264, height=30, command=self._on_density_change,
        ).pack(side="right")

        self._hc_var = ctk.BooleanVar(value=self._state.high_contrast)
        row = self._row(body1, "High Contrast Mode:")
        self._hc_switch = ctk.CTkSwitch(
            row, text=self._hc_label(self._state.high_contrast), variable=self._hc_var,
            progress_color=Colors.PRIMARY, text_color=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY, Fonts.SIZE_SM), command=self._on_hc_toggle,
        )
        self._hc_switch.pack(side="right")

        row = self._row(body1, "Active UI Font Family:")
        ctk.CTkLabel(row, text=Fonts.FAMILY, font=(Fonts.FAMILY_MONO, Fonts.SIZE_SM),
                     text_color=Colors.PRIMARY).pack(side="right")

        # ── 2. Role-specific school details ───────────────────────────────────
        if role == ROLE_ADMIN:
            card2 = self._card(parent, "🏫  Institutional Profile & Academic Session")
            row = self._row(card2, "Institution Name:")
            self._name_entry = ctk.CTkEntry(row, width=264, height=30, fg_color=Colors.BG_CARD,
                                            border_color=Colors.BORDER, text_color=Colors.TEXT_PRIMARY)
            self._name_entry.insert(0, self._settings.get("school_name", "Dar-e-Arqam School"))
            self._name_entry.pack(side="right")
            self._name_entry.bind("<Return>",   lambda e: self._save_settings())
            self._name_entry.bind("<FocusOut>", lambda e: self._save_settings(silent_if_unchanged=True))

            self._sess_var = ctk.StringVar(value=self._settings.get("academic_session", "2025-2026"))
            row = self._row(card2, "Academic Session:")
            self._menu(row, ["2024-2025", "2025-2026", "2026-2027"], self._sess_var)

            self._term_var = ctk.StringVar(value=self._settings.get("current_term", "First Term (Mid-Term)"))
            row = self._row(card2, "Active Academic Term:")
            self._menu(row, ["First Term (Mid-Term)", "Second Term (Pre-Finals)", "Final Examination Session"], self._term_var)
        else:
            school  = self._settings.get("school_name", "Dar-e-Arqam School")
            session = self._settings.get("academic_session", "2025-2026")
            if role == ROLE_TEACHER:
                card2 = self._card(parent, "🏫  Teaching Context & Academic Session")
                user  = self._state.current_user or {}
                second = ("Homeroom Class:", user.get("class") or "—")
            else:
                card2 = self._card(parent, "🏫  Linked Student & School Details")
                child = self._state.get_linked_child() or {}
                second = ("Linked Student:", f"{child.get('name', '—')} · {child.get('class', '')}".strip(" ·"))
            for label, value in [("School:", school), second, ("Academic Session:", session)]:
                self._readonly(self._row(card2, label), value)
            ctk.CTkLabel(card2, text="School details are managed by your administrator.",
                         font=(Fonts.FAMILY, Fonts.SIZE_XS), text_color=Colors.TEXT_MUTED,
                         anchor="w").pack(anchor="w", pady=(8, 0))

    # ── small layout helpers ─────────────────────────────────────────────────
    def _card(self, parent, title: str, subtitle: str = "") -> ctk.CTkFrame:
        card = ctk.CTkFrame(parent, fg_color=Colors.BG_CARD, corner_radius=10,
                            border_width=1, border_color=Colors.DIVIDER)
        card.pack(fill="x", padx=Spacing.XL, pady=(0, Spacing.XL))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=Spacing.LG, pady=Spacing.LG)
        ctk.CTkLabel(inner, text=title, font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING, anchor="w").pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(inner, text=subtitle, font=(Fonts.FAMILY, Fonts.SIZE_SM),
                         text_color=Colors.TEXT_MUTED, anchor="w").pack(anchor="w", padx=(26, 0))
        ctk.CTkFrame(inner, fg_color="transparent", height=8).pack(fill="x")
        return inner

    def _row(self, parent, label: str) -> ctk.CTkFrame:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=5)
        ctk.CTkLabel(row, text=label, font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_PRIMARY).pack(side="left")
        return row

    def _menu(self, row, values, var):
        ctk.CTkOptionMenu(
            row, values=values, variable=var,
            fg_color=Colors.BG_INPUT, button_color=Colors.PRIMARY, button_hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_PRIMARY,
            width=264, height=30, command=lambda _v: self._save_settings(),
        ).pack(side="right")

    def _readonly(self, row, value: str):
        e = ctk.CTkEntry(row, width=280, height=30, fg_color=Colors.BG_MAIN,
                         border_color=Colors.BORDER, text_color=Colors.TEXT_SECONDARY)
        e.insert(0, value)
        e.configure(state="disabled")
        e.pack(side="right")

    @staticmethod
    def _hc_label(on: bool) -> str:
        return "On · High contrast" if on else "Off · Standard contrast"

    # ── actions (changes apply immediately – no separate Save button in Figma) ──
    def _on_density_change(self, value: str):
        self._state.ui_density = value
        self._state.settings["ui_density"] = value
        db.set_setting("ui_density", value)
        self._toast(f"Layout density set to {value}.", "info")

    def _on_hc_toggle(self):
        is_on = self._hc_var.get()
        self._state.high_contrast = is_on
        db.set_setting("high_contrast", str(is_on))
        self._hc_switch.configure(text=self._hc_label(is_on))
        self._toast(f"High contrast mode {'on' if is_on else 'off'}.", "info")

    def _save_settings(self, silent_if_unchanged: bool = False):
        """Admin only: persist institution name, session and term."""
        name = self._name_entry.get().strip()
        if not name:
            self._toast("Institution name can\u2019t be empty. Enter the school\u2019s full name.", "error")
            self._name_entry.delete(0, "end")
            self._name_entry.insert(0, self._state.settings.get("school_name", "Dar-e-Arqam School"))
            return
        new = {
            "school_name": name,
            "academic_session": self._sess_var.get(),
            "current_term": self._term_var.get(),
        }
        if silent_if_unchanged and all(self._state.settings.get(k) == v for k, v in new.items()):
            return
        for k, v in new.items():
            db.set_setting(k, v)
            self._state.settings[k] = v
        self._toast("School details saved.", "success")

    def _reset_sample_data(self):
        self._state.reload_from_db()
        self._toast("Local data mirrors refreshed from SQLite database.", "info")
