"""
app/screens/state_previews.py
"App-wide state previews" (Figma PDF p45) – a review-only page, outside the app navigation,
that opens each recovery / first-use message (PDF p25–30, p60, p64) in the real dialog component.

Open it from the sign-in screen with F2; "‹ Main sign-in screen" returns to sign-in.
"""
from __future__ import annotations

import customtkinter as ctk

from app.config import Colors, Fonts
from app.components.dialog import message_dialog

_PAD = 32

# (title, summary, button text, dialog kwargs)
SCENARIOS = [
    ("First use", "Role and school-issued credentials", "Preview first use", dict(
        overline="EduTrack", title="Welcome to EduTrack",
        subtitle="Choose your assigned role on the sign-in screen. Use the username and password provided by your school.",
        note="Administrators manage records. Teachers mark attendance and enter results. Parents review their child’s progress.",
        buttons=[("Continue to sign in", "primary", None)])),
    ("No internet", "Connection guidance and retry", "Preview no internet", dict(
        overline="EduTrack", title="You’re offline",
        subtitle="Check your Wi-Fi or mobile data, then try again.",
        note="Not saved. Stay on this screen until the connection returns so you can retry.", note_kind="warning",
        buttons=[("Go back", "secondary", None), ("Try again", "primary", None)])),
    ("Server error", "Plain-language recovery and retry", "Preview server error", dict(
        overline="EduTrack", title="EduTrack couldn’t load",
        subtitle="The service didn’t respond. Wait a moment and try again.",
        note="If it keeps happening, contact your school office.", note_kind="error",
        buttons=[("Go back", "secondary", None), ("Try again", "primary", None)])),
    ("Session expired", "Return to sign-in", "Preview session expired", dict(
        overline="EduTrack", title="Your session expired",
        subtitle="Sign in again to protect student and school information.",
        note="Unsaved changes aren’t included in saved records.", note_kind="warning",
        buttons=[("Sign in again", "primary", None)])),
    ("Notification permission denied", "Continue without alerts", "Preview notification permission denied", dict(
        overline="EduTrack", title="Notifications are turned off",
        subtitle="You can still check EduTrack for updates.",
        note="To receive alerts, allow notifications in your device settings.",
        buttons=[("Continue without alerts", "primary", None)])),
    ("Sign-in validation", "Required fields and sign-in guidance", "Preview sign-in validation", dict(
        overline="Sign in", title="Check your sign-in details",
        subtitle="Sign-in needs a role, a username and a password.",
        note="Use your school-issued username. If you’ve forgotten it, contact your school office.",
        buttons=[("Back to sign in", "primary", None)])),
    ("Empty attendance register", "Return to the class and date filters", "Preview empty attendance register", dict(
        overline="Teacher", title="No students to mark",
        subtitle="No students are assigned to the selected class and date.",
        note="Choose another class or date, then load the register again.",
        buttons=[("Back to filters", "primary", None)])),
    ("Empty report results", "Return to the report filters", "Preview empty report results", dict(
        overline="Admin", title="No matching records",
        subtitle="There are no records for this combination of report filters.",
        note="Choose a wider set of filters or select another report.",
        buttons=[("Back to filters", "primary", None)])),
]


class StatePreviewScreen(ctk.CTkFrame):
    def __init__(self, parent, on_back):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)

        head = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, corner_radius=0, height=88)
        head.pack(fill="x")
        head.pack_propagate(False)
        inner = ctk.CTkFrame(head, fg_color="transparent")
        inner.pack(side="left", padx=_PAD)
        ctk.CTkLabel(inner, text="App-wide state previews", font=(Fonts.FAMILY, 24, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING).pack(anchor="w")
        ctk.CTkLabel(inner, text="Review only · This screen is not part of the EduTrack app navigation",
                     font=(Fonts.FAMILY, Fonts.SIZE_LG), text_color=Colors.TEXT_MUTED).pack(anchor="w")

        page = ctk.CTkScrollableFrame(self, fg_color=Colors.BG_MAIN, corner_radius=0)
        page.pack(fill="both", expand=True)

        ctk.CTkButton(page, text="‹  Main sign-in screen", height=44, corner_radius=8,
                      font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD), fg_color=Colors.BG_CARD,
                      hover_color="#F1F5F9", border_width=1, border_color=Colors.BORDER,
                      text_color=Colors.PRIMARY, command=on_back).pack(anchor="w", padx=_PAD, pady=(28, 0))
        ctk.CTkLabel(page, text="Recovery and first-use states", font=(Fonts.FAMILY, 24, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING).pack(anchor="w", padx=_PAD, pady=(24, 0))
        ctk.CTkLabel(page, text="Open a scenario to review the message and its way forward.",
                     font=(Fonts.FAMILY, Fonts.SIZE_LG), text_color=Colors.TEXT_MUTED).pack(anchor="w", padx=_PAD, pady=(6, 12))

        for title, summary, button, kwargs in SCENARIOS:
            row = ctk.CTkFrame(page, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1, border_color=Colors.BORDER)
            row.pack(fill="x", padx=_PAD, pady=(8, 0))
            txt = ctk.CTkFrame(row, fg_color="transparent")
            txt.pack(side="left", padx=18, pady=12)
            ctk.CTkLabel(txt, text=title, font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD),
                         text_color=Colors.TEXT_HEADING).pack(anchor="w")
            ctk.CTkLabel(txt, text=summary, font=(Fonts.FAMILY, Fonts.SIZE_LG),
                         text_color=Colors.TEXT_MUTED).pack(anchor="w")
            ctk.CTkButton(row, text=button, height=44, corner_radius=8,
                          font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD), fg_color=Colors.BG_CARD,
                          hover_color="#F1F5F9", border_width=1, border_color=Colors.BORDER,
                          text_color=Colors.PRIMARY,
                          command=lambda k=kwargs: message_dialog(self, **k)).pack(side="right", padx=18)
        ctk.CTkFrame(page, fg_color="transparent", height=28).pack()
