"""
app/screens/class_views.py
Drill-down pages from the Figma Hi-Fi file (PDF pages 42–44):

  * ClassTimetableScreen   – Admin  · "Class timetable"   (Dashboard → Class Timetable)
  * AttendanceMatrixScreen – Admin  · "Attendance matrix" (Dashboard → Full Matrix)
  * ClassReportScreen      – Teacher· "Class report"      (Dashboard → Class Reports)

All three share the same layout: a "‹ Back" button, a page heading with a one-line summary,
a bordered table and (where needed) an empty-state card. Data comes from the SQLite mirrors in AppState.
"""
from __future__ import annotations

from datetime import date

import customtkinter as ctk

from app.config import Colors, Fonts
from app.components.state_view import StateView
from app.data.sample_data import DAYS, PERIODS

_HEAD_BG = "#E8EEF7"
_ROW_ALT = "#F7F9FC"
_PAD = 32


def _long_date(d: date) -> str:
    return f"{d.day} {d.strftime('%B %Y')}"


class _DrillDownScreen(ctk.CTkFrame):
    """Shared scaffold: state view + scrollable page with back button and heading."""

    BACK_TEXT = "Dashboard"

    def __init__(self, parent, state, navigate_fn, toast_fn):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._state = state
        self._navigate = navigate_fn
        self._toast = toast_fn

        self._state_view = StateView(self, on_retry=lambda: self._on_state_switch("content"),
                                     on_action=lambda: self._navigate("dashboard"))
        self._state_view.pack(fill="both", expand=True)
        self._page = ctk.CTkScrollableFrame(self._state_view.content_area, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._page.pack(fill="both", expand=True)

        back = ctk.CTkButton(
            self._page, text=f"‹  {self.BACK_TEXT}", height=44, corner_radius=8, anchor="w",
            font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD), fg_color=Colors.BG_CARD, hover_color="#F1F5F9",
            border_width=1, border_color=Colors.BORDER, text_color=Colors.PRIMARY,
            command=lambda: self._navigate("dashboard"),
        )
        back.pack(anchor="w", padx=_PAD, pady=(28, 0))
        self._build()

    # Heading block: big title + one-line summary, optional widget on the right
    def _heading(self, title: str, summary: str):
        row = ctk.CTkFrame(self._page, fg_color="transparent")
        row.pack(fill="x", padx=_PAD, pady=(24, 0))
        left = ctk.CTkFrame(row, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        self._title_lbl = ctk.CTkLabel(left, text=title, font=(Fonts.FAMILY, 24, Fonts.WEIGHT_BOLD),
                                       text_color=Colors.TEXT_HEADING, anchor="w")
        self._title_lbl.pack(anchor="w")
        self._summary_lbl = ctk.CTkLabel(left, text=summary, font=(Fonts.FAMILY, Fonts.SIZE_LG),
                                         text_color=Colors.TEXT_MUTED, anchor="w", justify="left", wraplength=760)
        self._summary_lbl.pack(anchor="w", pady=(6, 0))
        return row

    def _table(self, columns: list[tuple[str, int]], rows: list[list[tuple[str, bool]]], row_height: int = 50):
        """columns: (label, weight). rows: list of cells (text, bold)."""
        card = ctk.CTkFrame(self._page, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1,
                            border_color=Colors.BORDER)
        card.pack(fill="x", padx=_PAD, pady=(20, 0))
        all_rows = [[(c, True) for c, _ in columns]] + rows
        for r_idx, cells in enumerate(all_rows):
            bg = _HEAD_BG if r_idx == 0 else (Colors.BG_CARD if r_idx % 2 else _ROW_ALT)
            rf = ctk.CTkFrame(card, fg_color=bg, corner_radius=8 if r_idx == 0 else 0)
            rf.pack(fill="x", padx=1, pady=(1, 0) if r_idx == 0 else 0)
            for c_idx, (_, weight) in enumerate(columns):
                rf.grid_columnconfigure(c_idx, weight=weight, uniform="col")
            for c_idx, (text, bold) in enumerate(cells):
                ctk.CTkLabel(
                    rf, text=text, anchor="w", justify="left",
                    font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD if bold else Fonts.WEIGHT_NORMAL),
                    text_color=Colors.TEXT_HEADING if bold else Colors.TEXT_PRIMARY, wraplength=230,
                ).grid(row=0, column=c_idx, sticky="nw", padx=(16, 4), pady=12)
        ctk.CTkFrame(card, fg_color="transparent", height=2).pack(fill="x")
        return card

    def _empty_card(self, title: str, message: str, button: str, command):
        card = ctk.CTkFrame(self._page, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1,
                            border_color=Colors.BORDER)
        card.pack(fill="x", padx=_PAD, pady=(20, 0))
        ctk.CTkLabel(card, text="EMPTY STATE", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                     text_color=Colors.PRIMARY).pack(anchor="w", padx=24, pady=(20, 0))
        ctk.CTkLabel(card, text=title, font=(Fonts.FAMILY, Fonts.SIZE_2XL, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING).pack(anchor="w", padx=24, pady=(6, 0))
        ctk.CTkLabel(card, text=message, font=(Fonts.FAMILY, Fonts.SIZE_LG), text_color=Colors.TEXT_MUTED,
                     wraplength=800, justify="left").pack(anchor="w", padx=24, pady=(6, 0))
        ctk.CTkButton(card, text=button, height=44, corner_radius=8, font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD),
                      fg_color=Colors.BG_CARD, hover_color="#F1F5F9", border_width=1, border_color=Colors.BORDER,
                      text_color=Colors.PRIMARY, command=command).pack(anchor="w", padx=24, pady=(14, 22))

    def _primary_button(self, text: str, command):
        ctk.CTkButton(self._page, text=text, height=46, corner_radius=8,
                      font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD), fg_color=Colors.PRIMARY,
                      hover_color=Colors.PRIMARY_DARK, text_color=Colors.TEXT_WHITE,
                      command=command).pack(anchor="w", padx=_PAD, pady=(24, 28))

    def _on_state_switch(self, mode: str):
        sv = self._state_view
        if mode == "content":
            sv.set_state("content")
        elif mode == "empty":
            sv.set_state("empty", title="Nothing to show yet",
                         message="There is no data for this page yet. Go back to the dashboard and try again later.",
                         action_text="Back to dashboard")
        elif mode == "loading":
            sv.set_state("loading", title="Loading…", message="Fetching the latest records.")
        elif mode == "error":
            sv.set_state("error", title="EduTrack couldn’t load",
                         message="The records didn’t load. Wait a moment and try again. If it keeps happening, contact your school office.")
        elif mode == "offline":
            sv.set_state("offline", title="You’re offline",
                         message="Check your Wi-Fi or mobile data, then try again.", action_text="Try again")

    def _build(self):  # pragma: no cover - overridden
        raise NotImplementedError


# ─────────────────────────────────────────────────────────────── Class timetable ──
class ClassTimetableScreen(_DrillDownScreen):
    def _build(self):
        classes = sorted(self._state.timetable, key=lambda n: (len(n), n)) or ["Class 6-A"]
        self._cls = "Class 6-A" if "Class 6-A" in classes else classes[0]
        head = self._heading(self._cls, "Weekly timetable · 8:00 AM to 1:00 PM")
        if len(classes) > 1:
            box = ctk.CTkFrame(head, fg_color="transparent")
            box.pack(side="right", anchor="s")
            ctk.CTkLabel(box, text="Class:", font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
                         text_color=Colors.TEXT_HEADING).pack(side="left", padx=(0, 8))
            ctk.CTkOptionMenu(box, values=classes, command=self._on_class, width=150, height=40,
                              font=(Fonts.FAMILY, Fonts.SIZE_LG), fg_color=Colors.BG_CARD,
                              button_color=Colors.PRIMARY, text_color=Colors.TEXT_PRIMARY,
                              variable=ctk.StringVar(value=self._cls)).pack(side="left")
        self._table_host = ctk.CTkFrame(self._page, fg_color="transparent")
        self._table_host.pack(fill="x")
        self._render()

    def _on_class(self, cls):
        self._cls = cls
        self._title_lbl.configure(text=cls)
        self._render()

    def _render(self):
        for w in self._table_host.winfo_children():
            w.destroy()
        # Short start-time headers as in Figma; the Zuhr slot is listed in the footnote.
        slots = [(i, p.split("–")[0]) for i, p in enumerate(PERIODS) if "Zuhr" not in p]
        grid = self._state.timetable.get(self._cls, {})
        rows = []
        for day in DAYS:
            subjects = grid.get(day, [])
            cells = [(day, True)]
            for i, _ in slots:
                if "Break" in PERIODS[i]:
                    cells.append(("Break", False))
                else:
                    subj = subjects[i] if i < len(subjects) else "—"
                    cells.append(("No period" if subj in ("—", "", None) else subj, False))
            rows.append(cells)
        columns = [("Day", 12)] + [(t, 8 if "Break" in PERIODS[i] else 12) for i, t in slots]
        parent_page = self._page
        self._page = self._table_host
        try:
            self._table(columns, rows)
            ctk.CTkLabel(self._table_host, text="Break: 10:15–10:30 AM · Zuhr: 12:45–1:00 PM",
                         font=(Fonts.FAMILY, Fonts.SIZE_LG), text_color=Colors.TEXT_MUTED).pack(
                anchor="w", padx=_PAD, pady=(20, 28))
        finally:
            self._page = parent_page


# ───────────────────────────────────────────────────────────── Attendance matrix ──
class AttendanceMatrixScreen(_DrillDownScreen):
    def _build(self):
        today = date.today()
        iso = today.isoformat()
        self._heading("Today’s attendance by class",
                      "The matrix shows a total only after a class register is available.")
        classes = sorted(self._state.classes, key=lambda c: (c.get("grade", 0), c.get("section", "")))
        rows, any_record = [], False
        for c in classes:
            recs = [r for r in self._state.attendance if r["class"] == c["name"] and r["date"] == iso]
            if recs:
                any_record = True
                present = sum(1 for r in recs if r["status"] in ("Present", "Late"))
                status = f"Submitted · {len(recs)} students"
                pct = f"{round(present / len(recs) * 100, 1)}%"
            else:
                status, pct = "No record available", "—"
            rows.append([(c["name"], True), (today.strftime("%d %b %Y").lstrip("0"), False), (status, False), (pct, False)])
        self._table([("Class and section", 10), ("Date", 8), ("Register status", 10), ("Attendance", 6)], rows)
        if not any_record:
            self._empty_card(
                "No class attendance totals yet",
                "Check again after class teachers submit their registers. A missing record is not counted as zero attendance.",
                "Back to dashboard", lambda: self._navigate("dashboard"))
        ctk.CTkFrame(self._page, fg_color="transparent", height=28).pack()


# ──────────────────────────────────────────────────────────────── Class report ──
class ClassReportScreen(_DrillDownScreen):
    BACK_TEXT = "Teacher dashboard"

    def _build(self):
        user = self._state.current_user or {}
        cls = user.get("class") or "Class 6-A"
        me = next((t for t in self._state.teachers if t["name"] == user.get("full_name")), {})
        subject = me.get("subject") or "Mathematics"
        marks = [m for m in self._state.marks if m["class"] == cls and m["subject"] == subject]
        assessments = list(dict.fromkeys(m["assessment"] for m in marks))
        assess = assessments[-1] if assessments else ""
        marks = [m for m in marks if m["assessment"] == assess]

        if not marks:
            self._heading(f"{subject} results", f"{cls} · no scores saved yet")
            self._empty_card("No results yet",
                             f"No {subject} marks are saved for {cls}. Enter marks first, then come back to this report.",
                             "Go to marks entry", lambda: self._navigate("marks"))
            return

        total = marks[0]["total_marks"] or 100
        pcts = [m["obtained"] / (m["total_marks"] or 100) * 100 for m in marks]
        n = len(marks)
        word = ["no", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"][n] if n <= 10 else str(n)
        self._heading(f"{subject} results",
                      f"{word} student score{'s' if n != 1 else ''} in the current class register · {total} marks possible")

        cards = ctk.CTkFrame(self._page, fg_color="transparent")
        cards.pack(fill="x", padx=_PAD, pady=(20, 0))
        below = sum(1 for p in pcts if p < 50)
        for col, (value, label) in enumerate([
            (f"{round(sum(pcts) / n, 1)}%", "Class average"),
            (f"{round(max(pcts), 1)}%", "Highest score"),
            (f"{below} of {n}", "Below 50%"),
        ]):
            cards.grid_columnconfigure(col, weight=1, uniform="c")
            card = ctk.CTkFrame(cards, fg_color=Colors.BG_CARD, corner_radius=10, border_width=1, border_color=Colors.BORDER)
            card.grid(row=0, column=col, sticky="nsew", padx=(0, 12 if col < 2 else 0))
            ctk.CTkLabel(card, text="RESULTS", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                         text_color=Colors.PRIMARY).pack(anchor="w", padx=20, pady=(18, 0))
            ctk.CTkLabel(card, text=value, font=(Fonts.FAMILY, Fonts.SIZE_2XL, Fonts.WEIGHT_BOLD),
                         text_color=Colors.TEXT_HEADING).pack(anchor="w", padx=20, pady=(6, 0))
            ctk.CTkLabel(card, text=label, font=(Fonts.FAMILY, Fonts.SIZE_XL),
                         text_color=Colors.TEXT_MUTED).pack(anchor="w", padx=20, pady=(4, 18))

        roll = {s["id"]: s.get("roll_no", "") for s in self._state.students}
        rows = sorted(
            ([(str(roll.get(m["student_id"], "")), True), (m["student_name"], False),
              (f"{m['obtained']} / {m['total_marks']}", False), (m.get("grade", ""), False)] for m in marks),
            key=lambda r: (len(r[0][0]), r[0][0]),
        )
        self._table([("Roll", 4), ("Student name", 13), ("Marks obtained", 7), ("Grade", 4)], rows)
        self._primary_button("Go to marks entry", lambda: self._navigate("marks"))
