"""
app/screens/teachers.py
Teacher Management screen – Admin only. Blue & White theme.
Full CRUD backed by local SQLite persistence layer with multi-state support.
"""

import customtkinter as ctk
from app.config import Colors, Fonts, Spacing, CARD_CORNER
from app.components.cards import SectionHeader, StatusBadge
from app.components.tables import DataTable
from app.components.state_view import StateView, StateSwitchDemoBar
from app.components.dialog import DesignDialog, confirm_dialog, success_dialog, role_overline


class TeachersScreen(ctk.CTkFrame):
    def __init__(self, parent, state, navigate_fn, toast_fn):
        super().__init__(parent, fg_color=Colors.BG_MAIN, corner_radius=0)
        self._state    = state
        self._navigate = navigate_fn
        self._toast    = toast_fn
        self._search_var = ctk.StringVar()
        self._build()

    def _build(self):
        pad = Spacing.XL

        ctk.CTkFrame(self, fg_color="transparent", height=Spacing.SM).pack(fill="x")  # top spacing (Figma: title lives in the top bar)

        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=pad, pady=(Spacing.SM, Spacing.SM))

        ctk.CTkButton(
            toolbar, text="+  Add Teacher",
            height=36, corner_radius=8,
            font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
            fg_color=Colors.PRIMARY, hover_color=Colors.PRIMARY_DARK,
            text_color=Colors.TEXT_WHITE,
            command=self._open_add_form,
        ).pack(side="left")  # Figma: Add Teacher on the left, no search field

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
            self._state_view.set_state("empty", title="No Teachers Found", message="No active faculty members registered in the selected department.", action_text="+ Add New Teacher")
        elif mode == "loading":
            self._state_view.set_state("loading", title="Fetching Faculty Directory...", message="Compiling teacher course assignments and homeroom links from SQLite.")
        elif mode == "error":
            self._state_view.set_state("error", title="Faculty Registry Lock", message="Failed to load faculty records from the local SQLite database.", error_details="ERR_SQLITE_TEACHERS_CORRUPT (Code 500)")
        elif mode == "offline":
            self._state_view.set_state("offline", title="Offline Faculty Records", message="Viewing offline teacher roster. All profile changes are cached permanently in SQLite.", action_text="Continue Editing")

    def _render_table_content(self, parent):
        pad = Spacing.XL

        # Stat chips
        chips = ctk.CTkFrame(parent, fg_color="transparent")
        chips.pack(fill="x", padx=pad, pady=(0, Spacing.SM))
        total    = len(self._state.teachers)
        active   = sum(1 for t in self._state.teachers if t["status"]=="Active")
        on_leave = sum(1 for t in self._state.teachers if t["status"]=="On Leave")
        chip_data = [
            ("Total",    total,    Colors.PRIMARY, Colors.PRIMARY_LIGHT),
            ("Active",   active,   Colors.SUCCESS, Colors.SUCCESS_BG),
            ("On Leave", on_leave, Colors.WARNING, Colors.WARNING_BG),
        ]
        for label, val, color, bg in chip_data:
            chip = ctk.CTkFrame(chips, fg_color=bg, corner_radius=8, border_width=1, border_color=color)
            chip.pack(side="left", padx=(0, Spacing.SM))
            ctk.CTkLabel(chip, text=f"  {val}  {label}  ", font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD), text_color=color).pack(padx=4, pady=4)

        columns = [
            {"key": "id",              "label": "ID",          "width": 60,  "align": "w"},
            {"key": "name",            "label": "Teacher Name", "width": 180, "align": "w"},
            {"key": "subject",         "label": "Subject",      "width": 150, "align": "w"},
            {"key": "qualification",   "label": "Qualification","width": 160, "align": "w"},
            {"key": "experience",      "label": "Exp (Yrs)",    "width": 80,  "align": "center"},
            {"key": "phone",           "label": "Phone",        "width": 130, "align": "w"},
            {"key": "class_teacher_of","label": "Class Teacher","width": 110, "align": "w"},
            {"key": "status",          "label": "Status",       "width": 90,  "align": "center"},
        ]

        self._table = DataTable(
            parent,
            columns=columns,
            rows=self._state.teachers,
            on_edit=self._open_edit_form,
            on_delete=self._delete_teacher,
            row_color_fn=lambda r: "#FFFBF0" if r.get("status") == "On Leave" else None,
            show_search=False,
        )
        self._table.pack(fill="both", expand=True, padx=pad, pady=(0, pad))

    def _filter_table(self):
        q = self._search_var.get().strip().lower()
        if not q:
            self._table.refresh(self._state.teachers)
        else:
            filtered = [
                t for t in self._state.teachers
                if q in t["name"].lower() or q in t.get("subject", "").lower() or q in t.get("class_teacher_of", "").lower()
            ]
            self._table.refresh(filtered)

    # ── Dialog flows (Figma: Add teacher → Teacher added) ──────────────────────
    def _class_options(self) -> list[str]:
        names = sorted({c["name"] for c in self._state.classes}, key=lambda n: (len(n), n))
        return ["Not a class teacher"] + names

    def _subject_options(self) -> list[str]:
        subs = {t.get("subject", "") for t in self._state.teachers if t.get("subject")}
        subs |= {"Mathematics", "English", "Urdu", "Science", "Islamic Studies"}
        return sorted(subs)

    def _teacher_fields(self, row: dict | None):
        r = row or {}
        return [
            {"key": "name", "label": "Teacher name (required)", "placeholder": "Not entered", "value": r.get("name", "")},
            {"key": "subject", "label": "Subject (required)", "kind": "menu", "values": self._subject_options(),
             "placeholder": "Choose a subject", "value": r.get("subject", "")},
            {"key": "class", "label": "Class assignment", "kind": "menu", "values": self._class_options(),
             "value": r.get("class_teacher_of") or "Not a class teacher"},
            {"key": "phone", "label": "Phone", "placeholder": "Not entered", "value": r.get("phone", "")},
        ]

    def _validate(self, d) -> dict | None:
        v = d.values()
        errors = {}
        if not v["name"]:
            errors["name"] = "Enter the teacher\u2019s full name."
        if not v["subject"]:
            errors["subject"] = "Choose the subject this teacher teaches."
        if errors:
            d.set_errors(errors)
            return None
        return v

    def _open_add_form(self):
        DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Add teacher",
            subtitle="Enter the teacher\u2019s details for the staff registry.",
            fields=self._teacher_fields(None),
            buttons=[("Cancel", "secondary", None), ("Add teacher", "primary", self._add_teacher)],
            width=520,
        )

    def _add_teacher(self, d):
        v = self._validate(d)
        if v is None:
            return
        d.close()
        ids = {t["id"] for t in self._state.teachers}
        n = len(self._state.teachers) + 1
        while f"T{n:03d}" in ids:
            n += 1
        cls = "" if v["class"] == "Not a class teacher" else v["class"]
        data = {"id": f"T{n:03d}", "name": v["name"], "subject": v["subject"], "qualification": "—",
                "phone": v["phone"], "email": "", "experience": 0, "status": "Active", "class_teacher_of": cls}
        self._state.save_teacher(data)
        self._filter_table()
        where = f" and assigned to {cls}" if cls else ""
        success_dialog(self, overline=role_overline(self._state.current_role), title="Teacher added",
                       subtitle=f"{v['name']} was added to the staff registry{where}.")

    def _open_edit_form(self, row):
        DesignDialog(
            self, overline=role_overline(self._state.current_role), title="Edit teacher details",
            subtitle=f"{row['name']} \u00b7 {row['id']}",
            fields=self._teacher_fields(row),
            buttons=[("Cancel", "secondary", None), ("Save details", "primary", lambda d: self._save_edit(d, row))],
            width=520,
        )

    def _save_edit(self, d, row):
        v = self._validate(d)
        if v is None:
            return
        d.close()
        data = dict(row)
        data.update({"name": v["name"], "subject": v["subject"], "phone": v["phone"],
                     "class_teacher_of": "" if v["class"] == "Not a class teacher" else v["class"]})
        self._state.save_teacher(data)
        self._filter_table()
        success_dialog(self, overline=role_overline(self._state.current_role), title="Teacher details saved",
                       subtitle=f"{v['name']}\u2019s details were updated.")

    def _delete_teacher(self, row):
        confirm_dialog(
            self, overline=role_overline(self._state.current_role), title="Remove teacher?",
            subtitle=f"{row['name']} ({row['id']}) will be removed from the staff registry.",
            note="Classes they teach will need a new teacher. This can\u2019t be undone.",
            note_kind="warning", confirm_text="Remove teacher", danger=True,
            on_confirm=lambda: self._confirm_delete(row),
        )

    def _confirm_delete(self, row):
        self._state.delete_teacher(row["id"])
        self._filter_table()
        self._toast(f"{row['name']} was removed from the staff registry.", "warning")
