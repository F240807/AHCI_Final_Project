"""
app/screens/students.py
Student Management – Admin Only. Blue & White theme.
Full CRUD backed by local SQLite persistence layer with multi-state support.
"""

import re
from datetime import date

import customtkinter as ctk
from app.config import Colors, Fonts, Spacing, CARD_CORNER
from app.components.cards import SectionHeader, StatusBadge
from app.components.tables import DataTable
from app.components.state_view import StateView, StateSwitchDemoBar
from app.components.dialog import DesignDialog, confirm_dialog, success_dialog, role_overline


class StudentsScreen(ctk.CTkFrame):
    def __init__(self, parent, state, navigate_fn, toast_fn):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._state    = state
        self._navigate = navigate_fn
        self._toast    = toast_fn
        
        if not hasattr(self._state, "filters"):
            self._state.filters = {}
        
        initial_class_filter = self._state.filters.get("class", "All")
        self._class_filter = ctk.StringVar(value=initial_class_filter)
        
        self._build()
        
        if initial_class_filter != "All":
            self._apply_filter()

    def _build(self):
        pad = Spacing.XL

        ctk.CTkFrame(self, fg_color="transparent", height=Spacing.SM).pack(fill="x")  # top spacing (Figma: title lives in the top bar)

        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=pad, pady=(Spacing.SM, Spacing.SM))

        # Filter: Class
        ctk.CTkLabel(toolbar, text="Filter Class:", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD), text_color=Colors.TEXT_SECONDARY).pack(side="left", padx=(0, 4))
        class_names = ["All"] + sorted({s["class"] for s in self._state.students})
        
        ctk.CTkOptionMenu(
            toolbar,
            values=class_names,
            variable=self._class_filter,
            width=150, height=34,
            font=(Fonts.FAMILY, Fonts.SIZE_SM),
            fg_color=Colors.BG_CARD,
            button_color=Colors.PRIMARY,
            button_hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_PRIMARY,
            command=self._on_dropdown_filter_changed,
        ).pack(side="left", padx=(0, 14))

        # Search
        self._search_var = ctk.StringVar()
        # No textvariable: CustomTkinter hides the placeholder when one is bound.
        search = ctk.CTkEntry(
            toolbar,
            placeholder_text="🔍  Search student name or roll...",
            height=34, width=380, corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_SM),
            fg_color=Colors.BG_CARD, border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY, placeholder_text_color=Colors.TEXT_MUTED,
        )
        search.pack(side="left")
        search.bind("<KeyRelease>", lambda e: self._search_var.set(search.get()))
        self._search_var.trace_add("write", lambda *_: self._apply_filter())

        ctk.CTkButton(
            toolbar, text="+  Add Student",
            height=36, corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            fg_color=Colors.PRIMARY, hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_WHITE,
            command=self._open_add_form,
        ).pack(side="right")

        # ── StateView Container ───────────────────────────────────────────────
        self._state_view = StateView(
            self,
            on_retry=lambda: self._on_state_switch("content"),
            on_action=self._open_add_form,
        )
        self._state_view.pack(fill="both", expand=True)

        self._render_table_content(self._state_view.content_area)

    def _on_state_switch(self, mode: str):
        if mode == "content":
            self._state_view.set_state("content")
        elif mode == "empty":
            self._state_view.set_state("empty", title="No Students Found", message="No active student records matched the current class or search filter.", action_text="+ Add New Student")
        elif mode == "loading":
            self._state_view.set_state("loading", title="Fetching Student Registry...", message="Loading student demographics, guardian records, and attendance links from SQLite.")
        elif mode == "error":
            self._state_view.set_state("error", title="Student Database Lock", message="Failed to acquire read lock on SQLite data tables.", error_details="ERR_SQLITE_BUSY_LOCK (Code 503)")
        elif mode == "offline":
            self._state_view.set_state("offline", title="Offline Student Management", message="Operating on local encrypted database. All student modifications persist permanently.", action_text="Continue Editing")

    def _render_table_content(self, parent):
        pad = Spacing.XL

        # Summary Chips
        chips = ctk.CTkFrame(parent, fg_color="transparent")
        chips.pack(fill="x", padx=pad, pady=(0, Spacing.SM))
        total   = len(self._state.students)
        active  = sum(1 for s in self._state.students if s["status"] == "Active")
        male    = sum(1 for s in self._state.students if s["gender"] == "M")
        female  = sum(1 for s in self._state.students if s["gender"] == "F")
        for label, val, color, bg in [
            ("Total",   str(total),  Colors.PRIMARY, Colors.PRIMARY_LIGHT),
            ("Active",  str(active), Colors.SUCCESS, Colors.SUCCESS_BG),
            ("Male",    str(male),   Colors.INFO,    Colors.INFO_BG),
            ("Female",  str(female), Colors.ACCENT,  "#E0F2F1"),
        ]:
            chip = ctk.CTkFrame(chips, fg_color=bg, corner_radius=8, border_width=1, border_color=color)
            chip.pack(side="left", padx=(0, Spacing.SM))
            ctk.CTkLabel(chip, text=f"  {val}  {label}  ", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD), text_color=color).pack(padx=4, pady=4)

        columns = [
            {"key": "id",          "label": "ID",           "width": 60,  "align": "w"},
            {"key": "name",        "label": "Student Name",  "width": 160, "align": "w"},
            {"key": "class",       "label": "Class",         "width": 90, "align": "w"},
            {"key": "roll_no",     "label": "Roll #",        "width": 60,  "align": "center"},
            {"key": "gender",      "label": "Gender",        "width": 70,  "align": "center"},
            {"key": "parent_name", "label": "Parent/Guardian","width": 140, "align": "w"},
            {"key": "phone",       "label": "Phone",         "width": 115, "align": "w"},
            {"key": "status",      "label": "Status",        "width": 80,  "align": "center"},
        ]

        self._table = DataTable(
            parent,
            columns=columns,
            rows=self._state.students,
            on_edit=self._open_edit_form,
            on_delete=self._delete_student,
            on_view=self._view_student,
            row_color_fn=lambda r: "#F7FAFC" if r.get("status") == "Inactive" else None,
            show_search=False,
        )
        self._table.pack(fill="both", expand=True, padx=pad, pady=(0, pad))

    def _on_dropdown_filter_changed(self, choice):
        self._state.filters["class"] = choice
        self._apply_filter()

    def _apply_filter(self, choice=None):
        cls    = self._class_filter.get()
        query  = self._search_var.get().strip().lower()
        rows   = self._state.students
        if cls != "All":
            rows = [s for s in rows if s["class"] == cls]
        if query:
            rows = [s for s in rows if query in s["name"].lower()
                    or query in s.get("roll_no", "").lower()]
        self._table.refresh(rows)

    # ── Dialog flows (Figma: Add student → Check details → Review → Student added;
    #    Student details → Edit student details → Student details saved) ─────────
    def _class_names(self) -> list[str]:
        return sorted({c["name"] for c in self._state.classes},
                      key=lambda n: (len(n), n)) or ["Class 6-A"]

    def _open_add_form(self, prefill: dict | None = None):
        p = prefill or {}
        d = DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Add student",
            subtitle="Enter the student and guardian details for the school registry.",
            fields=[
                {"key": "name", "label": "Student name (required)", "placeholder": "Not entered", "value": p.get("name", "")},
                {"key": "class", "label": "Class and section (required)", "kind": "menu",
                 "values": self._class_names(), "placeholder": "Choose a class", "value": p.get("class", "")},
                {"key": "guardian", "label": "Guardian name and phone (required)",
                 "placeholder": "Not entered", "value": p.get("guardian", "")},
            ],
            buttons=[
                ("Cancel", "secondary", None),
                ("Use sample details", "secondary", self._fill_sample),
                ("Review student", "primary", self._review_new),
            ],
            width=520,
        )
        return d

    @staticmethod
    def _fill_sample(d):
        d.set("name", "Hiba Shah")
        d.set("class", "Class 6-A")
        d.set("guardian", "Zara Shah · 0300-0000000")
        d.set_errors({})
        d.set_header("Add student", "Enter the student and guardian details for the school registry.")

    def _review_new(self, d):
        v = d.values()
        g_name, g_phone = split_guardian(v["guardian"])
        errors = {}
        if not v["name"]:
            errors["name"] = "Enter the student\u2019s full name."
        if not v["class"]:
            errors["class"] = "Select a class and section."
        if not g_name or not g_phone:
            errors["guardian"] = "Enter a guardian name and a contact number."
        if errors:
            d.set_header("Check the student details", "Enter the required information before continuing.")
            d.set_errors(errors)
            return
        d.close()
        data = {"name": v["name"], "class": v["class"], "guardian": v["guardian"]}
        DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Review new student",
            subtitle="Check the information before adding this student to the registry.",
            fields=[
                {"key": "name", "label": "Student name", "kind": "readonly", "value": v["name"]},
                {"key": "class", "label": "Class and section", "kind": "readonly", "value": v["class"]},
                {"key": "guardian", "label": "Guardian contact", "kind": "readonly",
                 "value": f"{g_name} \u00b7 {g_phone}"},
            ],
            buttons=[
                ("Back", "secondary", lambda dd: (dd.close(), self._open_add_form(data))),
                ("Add student", "primary", lambda dd: self._add_student(dd, v["name"], v["class"], g_name, g_phone)),
            ],
            width=520,
        )

    def _add_student(self, d, name, cls, g_name, g_phone):
        d.close()
        existing_ids = {s["id"] for s in self._state.students}
        n = len(self._state.students) + 1
        while f"S{n:03d}" in existing_ids:
            n += 1
        rolls = [int(s["roll_no"]) for s in self._state.students
                 if s["class"] == cls and str(s.get("roll_no", "")).isdigit()]
        data = {
            "id": f"S{n:03d}", "name": name, "class": cls,
            "roll_no": str(max(rolls, default=0) + 1), "gender": "—",
            "parent_name": g_name, "phone": g_phone, "email": "",
            "admission_date": date.today().isoformat(), "status": "Active",
        }
        self._state.save_student(data)
        self._apply_filter()
        success_dialog(self, overline=role_overline(self._state.current_role), title="Student added",
                       subtitle=f"{name} was added to {cls}.")

    def _view_student(self, row):
        DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Student details",
            subtitle=f"{row['name']} \u00b7 {row['id']} \u00b7 {row.get('status', 'Active')}",
            fields=[
                {"key": "cr", "label": "Class and roll number", "kind": "readonly",
                 "value": f"{row['class']} \u00b7 Roll {row.get('roll_no', '—')}"},
                {"key": "g", "label": "Guardian", "kind": "readonly", "value": row.get("parent_name", "—")},
                {"key": "p", "label": "Phone", "kind": "readonly", "value": row.get("phone", "—") or "—"},
            ],
            buttons=[
                ("Back to students", "secondary", None),
                ("Edit details", "primary", lambda d: (d.close(), self._open_edit_form(row))),
            ],
            width=520,
        )

    def _open_edit_form(self, row):
        DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Edit student details",
            subtitle=f"{row['name']} \u00b7 {row['id']}",
            fields=[
                {"key": "name", "label": "Student name", "value": row["name"]},
                {"key": "class", "label": "Class", "kind": "menu", "values": self._class_names(), "value": row["class"]},
                {"key": "roll", "label": "Roll number", "value": row.get("roll_no", "")},
                {"key": "guardian", "label": "Guardian contact",
                 "value": f"{row.get('parent_name', '')} \u00b7 {row.get('phone', '')}".strip(" \u00b7")},
            ],
            buttons=[
                ("Cancel", "secondary", None),
                ("Save details", "primary", lambda d: self._save_edit(d, row)),
            ],
            width=520,
        )

    def _save_edit(self, d, row):
        v = d.values()
        g_name, g_phone = split_guardian(v["guardian"])
        errors = {}
        if not v["name"]:
            errors["name"] = "Enter the student\u2019s full name."
        if not v["roll"]:
            errors["roll"] = "Enter a roll number."
        if not g_name or not g_phone:
            errors["guardian"] = "Enter a guardian name and a contact number."
        if errors:
            d.set_errors(errors)
            return
        d.close()
        data = dict(row)
        data.update({"name": v["name"], "class": v["class"], "roll_no": v["roll"],
                     "parent_name": g_name, "phone": g_phone})
        self._state.save_student(data)
        self._apply_filter()
        success_dialog(self, overline=role_overline(self._state.current_role), title="Student details saved",
                       subtitle=f"{v['name']}\u2019s details were updated.")

    def _delete_student(self, row):
        confirm_dialog(
            self, overline=role_overline(self._state.current_role), title="Remove student?",
            subtitle=f"{row['name']} ({row['id']}, {row['class']}) will be removed from the registry.",
            note="Their attendance and marks stay in past reports. This can\u2019t be undone.",
            note_kind="warning", confirm_text="Remove student", danger=True,
            on_confirm=lambda: self._confirm_delete(row),
        )

    def _confirm_delete(self, row):
        self._state.delete_student(row["id"])
        self._apply_filter()
        self._toast(f"{row['name']} was removed from the registry.", "warning")


def split_guardian(text: str) -> tuple[str, str]:
    """Split "Zara Shah · 0300-0000000" (or "Zara Shah, 0300…") into name and phone."""
    m = re.search(r"\+?\d[\d\s-]{6,}\d", text or "")
    if not m:
        return (text or "").strip(" ·,-"), ""
    phone = m.group(0).strip()
    name = (text[:m.start()] + text[m.end():]).strip(" \u00b7,-\t")
    return name, phone
