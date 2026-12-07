"""
app/screens/login.py
Premium Blue & White Login Screen – EduTrack / Dar-e-Arqam School.
Matches the Phase 4 Figma login: brand panel + "Sign In" card with role selector.
In DEMO_MODE, choosing a role pre-fills that role's demo credentials.
"""

import customtkinter as ctk
from app.config import (
    Colors, Fonts, Spacing, ROLES, DEMO_USERS, DEMO_MODE,
    APP_NAME, SCHOOL_NAME, ROLE_ADMIN, ROLE_TEACHER, ROLE_PARENT,
)
from app.db.database import db
from app.components.dialog import message_dialog


class LoginScreen(ctk.CTkFrame):
    """Full-screen login page shown before authentication."""

    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color=Colors.SECONDARY, corner_radius=0)
        self._on_success = on_login_success
        self._error_var  = ctk.StringVar()
        self._role_var   = ctk.StringVar(value=ROLE_ADMIN)
        self._show_pass_var = ctk.BooleanVar(value=False)
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # ── Left panel – branding ─────────────────────────────────────────────
        left = ctk.CTkFrame(self, fg_color=Colors.PRIMARY, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")

        brand_inner = ctk.CTkFrame(left, fg_color="transparent")
        brand_inner.place(relx=0.5, rely=0.44, anchor="center")

        # Logo (Figma: dark-blue circle with graduation cap)
        icon_bg = ctk.CTkFrame(brand_inner, width=96, height=96,
                                fg_color="#0D47A1", corner_radius=48)
        icon_bg.pack(pady=(0, 18))
        icon_bg.pack_propagate(False)
        ctk.CTkLabel(icon_bg, text="🎓",
                     font=(Fonts.FAMILY, 44),
                     text_color=Colors.TEXT_WHITE).pack(expand=True)

        ctk.CTkLabel(
            brand_inner, text=APP_NAME,
            font=(Fonts.FAMILY, Fonts.SIZE_5XL, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_WHITE,
        ).pack()

        ctk.CTkLabel(
            brand_inner, text="School Management System",
            font=(Fonts.FAMILY, Fonts.SIZE_2XL),
            text_color="#E3F2FD",
        ).pack(pady=(4, 0))

        # ── Right panel – form ────────────────────────────────────────────────
        right = ctk.CTkFrame(self, fg_color="#F4F7FA", corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")

        card = ctk.CTkFrame(
            right,
            fg_color=Colors.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=Colors.DIVIDER,
        )
        card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.76)

        # Card inner
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40, pady=(40, 40))

        # Title (Figma: centred "Sign In")
        ctk.CTkLabel(
            inner, text="Sign In",
            font=(Fonts.FAMILY, Fonts.SIZE_4XL, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_PRIMARY,
        ).pack(pady=(0, 40))

        # Role selector
        self._make_label(inner, "Select Role")
        role_frame = ctk.CTkFrame(inner, fg_color=Colors.BG_CARD,
                                   corner_radius=8, border_width=1,
                                   border_color=Colors.BORDER)
        role_frame.pack(fill="x", pady=(2, 12))
        role_inner = ctk.CTkFrame(role_frame, fg_color="transparent")
        role_inner.pack(padx=10, pady=6)
        for role in ROLES:
            rb = ctk.CTkRadioButton(
                role_inner, text=role,
                variable=self._role_var, value=role,
                font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                text_color=Colors.TEXT_PRIMARY,
                fg_color=Colors.PRIMARY,
                hover_color=Colors.PRIMARY_DARK,
                command=self._prefill,
            )
            rb.pack(side="left", padx=(0, 14))

        # Username
        self._make_label(inner, "Username")
        self._username_entry = self._make_entry(inner, "Enter your username", False)

        # Password
        self._make_label(inner, "Password")
        self._password_entry = self._make_entry(inner, "Enter your password", True)
        self._password_entry.bind("<Return>", lambda e: self._attempt_login())

        # Show Password Toggle
        self._show_pass_btn = ctk.CTkCheckBox(
            inner, text="Show Password",
            variable=self._show_pass_var,
            onvalue=True, offvalue=False,
            font=(Fonts.FAMILY, Fonts.SIZE_XS),
            text_color=Colors.TEXT_SECONDARY,
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            command=self._toggle_password_visibility,
        )
        self._show_pass_btn.pack(anchor="w", pady=(0, 6))

        # Error message
        self._error_lbl = ctk.CTkLabel(
            inner, textvariable=self._error_var,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            text_color=Colors.DANGER,
            anchor="w",
        )
        self._error_lbl.pack(anchor="w", pady=(0, 4))

        # Login button
        ctk.CTkButton(
            inner, text="Sign In",
            height=42, corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_MD, Fonts.WEIGHT_BOLD),
            fg_color=Colors.PRIMARY,
            hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_WHITE,
            command=self._attempt_login,
        ).pack(fill="x", pady=(8, 0))

        # Pre-fill initial state
        self._prefill()

    def _make_label(self, parent, text: str):
        ctk.CTkLabel(
            parent, text=text,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
        ).pack(anchor="w", pady=(0, 2))

    def _make_entry(self, parent, placeholder: str, is_password: bool) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=38,
            corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_MD),
            fg_color=Colors.BG_CARD,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.TEXT_MUTED,
            show="●" if is_password else "",
        )
        entry.pack(fill="x", pady=(0, 8))
        entry.bind("<FocusIn>",  lambda e: entry.configure(border_color=Colors.BORDER_FOCUS))
        entry.bind("<FocusOut>", lambda e: entry.configure(border_color=Colors.BORDER))
        return entry

    def _toggle_password_visibility(self):
        if self._show_pass_var.get():
            self._password_entry.configure(show="")
        else:
            self._password_entry.configure(show="●")

    def _prefill(self):
        role = self._role_var.get()
        self._username_entry.delete(0, "end")
        self._password_entry.delete(0, "end")
        if DEMO_MODE:
            user = DEMO_USERS.get(role, {})
            self._username_entry.insert(0, user.get("username", ""))
            self._password_entry.insert(0, user.get("password", ""))
        self._show_pass_var.set(False)
        self._password_entry.configure(show="●")
        self._error_var.set("")

    def _quick_login(self, role: str):
        if not DEMO_MODE:
            return
        self._role_var.set(role)
        self._prefill()
        self._attempt_login()

    def _focus_missing(self):
        target = self._username_entry if not self._username_entry.get().strip() else self._password_entry
        try:
            target.focus_set()
        except Exception:
            pass

    def _attempt_login(self):
        role     = self._role_var.get()
        username = self._username_entry.get().strip()
        password = self._password_entry.get().strip()

        if not username or not password:
            self._error_var.set("⚠  Enter both your username and password to sign in.")
            # Figma p30: "Check your sign-in details"
            message_dialog(
                self, overline="Sign in", title="Check your sign-in details",
                subtitle="Sign-in needs a role, a username and a password.",
                note="Use your school-issued username. If you\u2019ve forgotten it, contact your school office.",
                buttons=[("Back to sign in", "primary", self._focus_missing)],
            )
            return

        # 1. Try authenticating via SQLite database
        db_user = db.authenticate_user(username, password)
        if db_user:
            # If authenticated user has matching role or allows role override in demo
            user_role = db_user.get("role", role)
            self._error_var.set("")
            self._on_success(user_role, db_user)
            return

        # 2. Fallback to DEMO_USERS if DEMO_MODE is active
        if DEMO_MODE:
            expected = DEMO_USERS.get(role, {})
            if username == expected.get("username") and password == expected.get("password"):
                self._error_var.set("")
                self._on_success(role, expected)
                return

        self._error_var.set(f"✕  Wrong username or password for the {role} role. Check both and try again.")