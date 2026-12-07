"""
app/screens/parent_dashboard.py
Parent Portal – Child Performance & Guardian Communication Dashboard.
Provides real-time visibility into attendance, grade breakdown, timetable, and teacher notes.
Addresses CS3014 Section 1 (Parent visibility gap) and Section 2 (Deep HCI interaction).
"""

import customtkinter as ctk
from datetime import date
from app.config import (
    Colors, Fonts, Spacing, CARD_CORNER, ROLE_PARENT,
)
from app.components.cards import MetricCard, AlertCard, SectionHeader, StatusBadge
from app.components.state_view import StateView, StateSwitchDemoBar
from app.components.dialog import DesignDialog, success_dialog
from app.db.database import db


class ParentDashboardScreen(ctk.CTkFrame):
    """Parent dashboard centered around the linked student's academic journey."""

    def __init__(self, parent, state, navigate_fn, toast_fn):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._state    = state
        self._navigate = navigate_fn
        self._toast    = toast_fn
        self._child    = self._state.get_linked_child()
        self._build()

    def _build(self):
        pad = Spacing.XL

        ctk.CTkFrame(self, fg_color="transparent", height=Spacing.SM).pack(fill="x")  # top spacing

        self._state_view = StateView(
            self,
            on_retry=lambda: self._on_state_switch("content"),
            on_action=lambda: self._navigate("help"),
        )
        self._state_view.pack(fill="both", expand=True)

        # Build main content inside state view
        scroll = ctk.CTkScrollableFrame(self._state_view.content_area, fg_color=Colors.BG_MAIN, corner_radius=0)
        scroll.pack(fill="both", expand=True)
        self._render_dashboard_content(scroll)

    def _on_state_switch(self, mode: str):
        if mode == "content":
            self._state_view.set_state("content")
        elif mode == "empty":
            self._state_view.set_state(
                "empty",
                title="No Linked Student Record",
                message="Your guardian account is not currently linked with any active student in the school registry.",
                action_text="Contact School Helpdesk",
            )
        elif mode == "loading":
            self._state_view.set_state(
                "loading",
                title="Synchronizing Child Gradebook...",
                message="Retrieving term scores, attendance logs, and teacher remarks from the school database.",
            )
        elif mode == "error":
            self._state_view.set_state(
                "error",
                title="Connection Timed Out",
                message="Unable to reach the school local records server. Please verify your network or retry.",
                error_details="ERR_PARENT_PORTAL_SYNC_TIMEOUT (Code 504)",
            )
        elif mode == "offline":
            self._state_view.set_state(
                "offline",
                title="Viewing Cached Child Report",
                message="You are viewing the offline snapshot of your child's data. Changes will sync when online.",
                action_text="Refresh Cached Data",
            )

    def _render_dashboard_content(self, parent):
        pad = Spacing.XL
        child = self._child or {
            "name": "Fatima Bibi Chaudhry",
            "class": "Class 8-A",
            "roll_no": "3",
            "id": "S003",
            "parent_name": "Rao Chaudhry",
        }

        # Calculate student stats
        att_pct = self._state.compute_attendance_pct(child["id"])
        child_marks = [m for m in self._state.marks if m["student_id"] == child["id"]]
        if child_marks:
            avg_score = round(sum(m["obtained"] for m in child_marks) / sum(m["total_marks"] for m in child_marks) * 100, 1)
        else:
            avg_score = 86.5

        # ── 1. Student Hero Profile Banner ────────────────────────────────────
        banner = ctk.CTkFrame(parent, fg_color=Colors.SECONDARY, corner_radius=12, height=115)
        banner.pack(fill="x", padx=pad, pady=(Spacing.SM, 0))
        banner.pack_propagate(False)

        # Left Info
        bi = ctk.CTkFrame(banner, fg_color="transparent")
        bi.place(relx=0.02, rely=0.5, anchor="w")

        # Avatar circle
        avatar_col = ctk.CTkFrame(bi, fg_color="transparent")
        avatar_col.pack(side="left", padx=(0, 14))
        av = ctk.CTkFrame(avatar_col, width=54, height=54, fg_color=Colors.PARENT_ACCENT, corner_radius=27)
        av.pack()
        av.pack_propagate(False)
        ctk.CTkLabel(av, text="👧", font=(Fonts.FAMILY, 24)).pack(expand=True)

        txt_col = ctk.CTkFrame(bi, fg_color="transparent")
        txt_col.pack(side="left")

        ctk.CTkLabel(
            txt_col,
            text=f"{child['name']}",
            font=(Fonts.FAMILY, Fonts.SIZE_2XL, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_WHITE,
        ).pack(anchor="w")

        ctk.CTkLabel(
            txt_col,
            text=f"{child['class']}  ·  Roll No: {child.get('roll_no', '3')}  ·  Student ID: {child['id']}  ·  Homeroom: {self._homeroom_teacher()}",
            font=(Fonts.FAMILY, Fonts.SIZE_SM),
            text_color="#BBDEFB",
        ).pack(anchor="w", pady=(2, 0))

        badge_row = ctk.CTkFrame(txt_col, fg_color="transparent")
        badge_row.pack(anchor="w", pady=(4, 0))
        StatusBadge(badge_row, "Active").pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            badge_row,
            text="Fee Status: Paid (April 2026)  ·  Conduct: Excellent",
            font=(Fonts.FAMILY, Fonts.SIZE_XS),
            text_color="#90CAF9",
        ).pack(side="left")

        # Quick Leave & Teacher Action on Right
        btn_area = ctk.CTkFrame(banner, fg_color="transparent")
        btn_area.place(relx=0.98, rely=0.5, anchor="e")

        ctk.CTkButton(
            btn_area,
            text="✉  Message Teacher",
            height=34,
            corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            fg_color="#3949AB",
            text_color=Colors.TEXT_WHITE,
            hover_color="#283593",
            command=self._open_contact_dialog,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            btn_area,
            text="📝  Request Leave",
            height=34,
            corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            fg_color=Colors.PRIMARY,
            text_color=Colors.TEXT_WHITE,
            hover_color=Colors.PRIMARY_DARK,
            command=self._open_leave_dialog,
        ).pack(side="right")

        # ── 2. KPI Metrics with Drill-Down Clicks ─────────────────────────────
        SectionHeader(parent, "Child Academic Overview", "Click any metric card for full details"
                      ).pack(fill="x", padx=pad, pady=(Spacing.XL, Spacing.SM))

        kpi_frame = ctk.CTkFrame(parent, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=pad)

        kpis = [
            ("Attendance Rate", f"{att_pct}%", Colors.SUCCESS if att_pct >= 85 else Colors.WARNING,
             "30-Day presence tracker", "+2.1% this month", Colors.SUCCESS, lambda: self._navigate("attendance")),
            ("Term Average", f"{avg_score}%", Colors.PRIMARY,
             "Overall exam performance", "Grade A", Colors.SUCCESS, lambda: self._navigate("marks")),
            ("Class Standing", "3rd of 33", Colors.INFO,
             "Rank in Class 8-A", "Top 10% Decile", Colors.SUCCESS, lambda: self._navigate("marks")),
            ("Next Exam", "12 Oct 2026", Colors.PARENT_ACCENT,
             "Mid-Term Mathematics", "In 17 Days", Colors.TEXT_MUTED, lambda: self._navigate("timetable")),
        ]

        for col, (title, val, acc, sub, tr, tc, cmd) in enumerate(kpis):
            kpi_frame.columnconfigure(col, weight=1)
            MetricCard(
                kpi_frame,
                title=title,
                value=val,
                icon="●",
                accent=acc,
                sub_label=sub,
                trend=tr,
                trend_color=tc,
                command=cmd,
                value_size=24,
            ).grid(row=0, column=col, padx=(0, Spacing.MD if col < 3 else 0), sticky="nsew", ipady=4)

        # ── 3. Two-Column Layout: Subject Scores & Attendance Breakdown ────────
        cols = ctk.CTkFrame(parent, fg_color="transparent")
        cols.pack(fill="both", expand=True, padx=pad, pady=(Spacing.XL, pad))
        cols.columnconfigure(0, weight=6)
        cols.columnconfigure(1, weight=4)

        # Left Column: Recent Subject Performance Breakdown
        left_card = ctk.CTkFrame(cols, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1, border_color=Colors.BORDER)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, Spacing.MD))

        lc_head = ctk.CTkFrame(left_card, fg_color="transparent")
        lc_head.pack(fill="x", padx=Spacing.LG, pady=(Spacing.LG, Spacing.SM))
        ctk.CTkLabel(
            lc_head,
            text="📊  Subject Score Breakdown (Mid-Term)",
            font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_HEADING,
        ).pack(side="left")
        ctk.CTkButton(
            lc_head, text="Full Gradebook ↗",
            height=28, width=120, corner_radius=6,
            font=(Fonts.FAMILY, Fonts.SIZE_XS, Fonts.WEIGHT_BOLD),
            fg_color=Colors.BG_INPUT, text_color=Colors.PRIMARY,
            command=lambda: self._navigate("marks"),
        ).pack(side="right")

        # Render Subject Bars
        subj_container = ctk.CTkFrame(left_card, fg_color="transparent")
        subj_container.pack(fill="both", expand=True, padx=Spacing.LG, pady=(0, Spacing.LG))

        sample_subjects = [
            ("Mathematics", 92, 100, "A+"),
            ("Physics", 88, 100, "A"),
            ("Urdu Language", 90, 100, "A+"),
            ("English Lit", 82, 100, "A"),
            ("Chemistry", 79, 100, "B+"),
            ("Islamic Studies", 95, 100, "A+"),
        ]

        for sname, obt, tot, grd in sample_subjects:
            row = ctk.CTkFrame(subj_container, fg_color="transparent")
            row.pack(fill="x", pady=6)

            # Label + Grade
            r_top = ctk.CTkFrame(row, fg_color="transparent")
            r_top.pack(fill="x")
            ctk.CTkLabel(r_top, text=sname, font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD), text_color=Colors.TEXT_PRIMARY).pack(side="left")
            ctk.CTkLabel(r_top, text=f"{obt}/{tot}  ({grd})", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD), text_color=Colors.PRIMARY).pack(side="right")

            # Progress bar
            bar = ctk.CTkProgressBar(row, height=8, corner_radius=4, progress_color=Colors.PRIMARY)
            bar.pack(fill="x", pady=(3, 0))
            bar.set(obt / tot)

        # Right Column: Teacher Remarks & Announcements
        right_card = ctk.CTkFrame(cols, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1, border_color=Colors.BORDER)
        right_card.grid(row=0, column=1, sticky="nsew")

        rc_head = ctk.CTkFrame(right_card, fg_color="transparent")
        rc_head.pack(fill="x", padx=Spacing.LG, pady=(Spacing.LG, Spacing.SM))
        ctk.CTkLabel(
            rc_head,
            text="💬  Homeroom Teacher's Note",
            font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
            text_color=Colors.TEXT_HEADING,
        ).pack(anchor="w")

        # Note Card
        note_box = ctk.CTkFrame(right_card, fg_color=Colors.PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=Colors.BORDER)
        note_box.pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.MD))
        ctk.CTkLabel(
            note_box,
            text="“Fatima has demonstrated remarkable analytical thinking in Mathematics and science practicals this term. Her attendance is consistent and she actively participates in classroom discussions. Keep up the high standard!”",
            font=(Fonts.FAMILY, Fonts.SIZE_SM),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=320,
            justify="left",
        ).pack(padx=14, pady=12)

        ctk.CTkLabel(
            note_box,
            text=f"— {self._homeroom_teacher()} (Class Teacher, {(self._child or {}).get('class', 'Class 8-A')})  ·  18 Sep 2026",
            font=(Fonts.FAMILY, Fonts.SIZE_XS, Fonts.WEIGHT_BOLD),
            text_color=Colors.PRIMARY,
        ).pack(anchor="e", padx=14, pady=(0, 10))

        # Important Notice Card
        AlertCard(
            right_card,
            title="Parent-Teacher Meeting",
            message="Scheduled for Saturday, 17th October 2026 at 10:00 AM in Hall-B. Please bring the mid-term progress booklet.",
            kind="info",
        ).pack(fill="x", padx=Spacing.LG, pady=(0, Spacing.LG))

    # ── Dialogs ───────────────────────────────────────────────────────────────

    def _homeroom_teacher(self) -> str:
        cls = (self._child or {}).get("class", "")
        for t in self._state.teachers:
            if t.get("class_teacher_of") == cls:
                return t["name"]
        return "the homeroom teacher"

    def _guardian_name(self) -> str:
        return (self._state.current_user or {}).get("full_name", "Parent")

    def _open_leave_dialog(self):
        """Figma: Request leave -> Leave request submitted."""
        today = date.today().strftime("%d %B %Y").lstrip("0")
        DesignDialog(
            self, overline="Parent", title="Request leave",
            subtitle=f"Send a leave request for {self._child['name']} \u00b7 {self._child['class']}.",
            note="Review the dates and reason before submitting the request.",
            fields=[
                {"key": "from", "label": "From", "value": today, "placeholder": "e.g. 16 November 2026"},
                {"key": "to", "label": "To", "value": today, "placeholder": "e.g. 16 November 2026"},
                {"key": "reason", "label": "Reason", "placeholder": "e.g. Medical appointment"},
            ],
            buttons=[("Cancel", "secondary", None), ("Submit request", "primary", self._submit_leave)],
            width=520,
        )

    def _submit_leave(self, d):
        v = d.values()
        errors = {}
        for key, what in (("from", "the first day of leave"), ("to", "the last day of leave")):
            if not v[key]:
                errors[key] = f"Enter {what}."
            elif _parse_day(v[key]) is None:
                errors[key] = "Use a date like 16 November 2026."
        if not errors and _parse_day(v["to"]) < _parse_day(v["from"]):
            errors["to"] = "The last day can\u2019t be before the first day."
        if not v["reason"]:
            errors["reason"] = "Enter a short reason, for example Medical appointment."
        if errors:
            d.set_errors(errors)
            return
        d.close()
        span = v["from"] if v["from"] == v["to"] else f"{v['from']} to {v['to']}"
        db.log_activity(self._guardian_name(), "Leave request",
                        f"{self._child['name']} ({self._child['class']}): {span} \u2013 {v['reason']}")
        success_dialog(self, overline="Parent", title="Leave request submitted",
                       subtitle=f"Your request for {span} is ready for teacher review.",
                       note="Pending review \u00b7 The class teacher will confirm it.")

    def _open_contact_dialog(self):
        """Figma: Message teacher -> Message sent."""
        teacher = self._homeroom_teacher()
        DesignDialog(
            self, overline="Parent", title="Message teacher",
            subtitle=f"Write to the homeroom teacher about {self._child['name']}.",
            fields=[
                {"key": "to", "label": "To", "kind": "readonly", "value": teacher},
                {"key": "msg", "label": "Message", "kind": "text", "height": 88},
            ],
            buttons=[("Cancel", "secondary", None), ("Send message", "primary", self._send_message)],
            width=520,
        )

    def _send_message(self, d):
        v = d.values()
        if not v["msg"]:
            d.set_errors({"msg": "Write your message before sending."})
            return
        d.close()
        db.log_activity(self._guardian_name(), "Message to teacher", f"To {v['to']}: {v['msg']}")
        success_dialog(self, overline="Parent", title="Message sent",
                       subtitle=f"Your message was sent to {v['to']}.",
                       note="Success \u00b7 The teacher will see it in EduTrack.")


def _parse_day(text: str):
    """Accept "16 November 2026", "16 Nov 2026" or "2026-11-16"."""
    from datetime import datetime
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            pass
    return None
