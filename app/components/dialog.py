"""
EduTrack – Design dialog (Figma Hi-Fi "dialog" pattern, PDF pages 25–65).

Every confirmation, form, success and recovery message in the Figma file uses the same card:

    ROLE OVERLINE            (12 px bold, blue)
    Title                    (24 px bold, navy)
    Subtitle                 (14 px, slate)
    [ tinted note ]          (info = light blue, success = light green, warning = light amber)
    Field label              (14 px bold)
    [ input ]                (44 px, 1 px border, red border + red hint on error)
                [Secondary] [Primary]

`DesignDialog` builds that card as a modal window. `confirm_dialog`, `success_dialog` and
`message_dialog` cover the common one-step cases.
"""
from __future__ import annotations

import customtkinter as ctk

from app.config import Colors, Fonts, ROLE_ADMIN, ROLE_TEACHER, ROLE_PARENT

# Dialog-specific tokens sampled from the Figma dialog frames
_OVERLINE   = "#1E5AA8"
_TITLE      = "#13233F"
_BODY       = "#475569"
_FIELD_BG   = "#FFFFFF"
_FIELD_BD   = "#CBD5E1"
_ERROR      = "#B42318"
_NOTES = {
    "info":    ("#EEF4FD", "#13233F"),
    "success": ("#E7F4EA", "#1E5E2B"),
    "warning": ("#FFF4E5", "#8A4B00"),
    "error":   ("#FDECEC", "#9B1C1C"),
}

_ROLE_OVERLINE = {ROLE_ADMIN: "ADMIN", ROLE_TEACHER: "TEACHER", ROLE_PARENT: "PARENT"}


def role_overline(role: str | None) -> str:
    """Overline text used above dialog titles ("ADMIN", "TEACHER", "PARENT")."""
    return _ROLE_OVERLINE.get(role or "", "EDUTRACK")


class DesignDialog(ctk.CTkToplevel):
    """Modal dialog in the Figma style.

    fields:  list of dicts – key, label, kind ("entry" | "menu" | "text" | "readonly"),
             value, placeholder, values (for menus).
    buttons: list of (text, style, callback) – style "primary" | "secondary" | "danger".
             The callback receives the dialog; it decides whether to close it.
    """

    def __init__(self, parent, *, overline: str, title: str, subtitle: str = "",
                 note: str = "", note_kind: str = "info", fields=(), buttons=(),
                 width: int = 480, window_title: str | None = None):
        super().__init__(parent)
        self._root_win = parent.winfo_toplevel()
        self._width = width
        self._inputs: dict[str, object] = {}
        self._errors: dict[str, ctk.CTkLabel] = {}
        self._kinds: dict[str, str] = {}
        self._menu_placeholders: dict[str, str] = {}
        self._frames: dict[str, object] = {}
        self._primary_cb = None

        self.title(window_title or title)
        self.resizable(False, False)
        self.configure(fg_color=_FIELD_BD)          # shows as a 1 px border around the card
        try:
            self.transient(self._root_win)
        except Exception:
            pass

        wrap = width - 56
        card = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, corner_radius=0)
        card.pack(fill="both", expand=True, padx=1, pady=1)
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=(24, 24))
        self._body = body

        ctk.CTkLabel(body, text=overline.upper(), font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                     text_color=_OVERLINE, anchor="w").pack(anchor="w")
        self._title_lbl = ctk.CTkLabel(body, text=title, font=(Fonts.FAMILY, 24, Fonts.WEIGHT_BOLD),
                                       text_color=_TITLE, anchor="w", justify="left", wraplength=wrap)
        self._title_lbl.pack(anchor="w", pady=(4, 0))
        self._sub_lbl = ctk.CTkLabel(body, text=subtitle, font=(Fonts.FAMILY, Fonts.SIZE_LG),
                                     text_color=_BODY, anchor="w", justify="left", wraplength=wrap)
        if subtitle:
            self._sub_lbl.pack(anchor="w", pady=(6, 0))

        if note:
            bg, fg = _NOTES.get(note_kind, _NOTES["info"])
            nf = ctk.CTkFrame(body, fg_color=bg, corner_radius=8)
            nf.pack(fill="x", pady=(16, 0))
            ctk.CTkLabel(nf, text=note, font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD), text_color=fg,
                         anchor="w", justify="left", wraplength=wrap - 32).pack(anchor="w", padx=16, pady=12)

        for f in fields:
            self._add_field(body, f, wrap)

        if buttons:
            row = ctk.CTkFrame(body, fg_color="transparent")
            row.pack(fill="x", pady=(20, 0))
            for text, style, cb in reversed(list(buttons)):
                btn = self._button(row, text, style, cb)
                btn.pack(side="right", padx=(10, 0))
                if style in ("primary", "danger") and self._primary_cb is None:
                    self._primary_cb = cb

        self.bind("<Escape>", lambda e: self.close())
        self.bind("<Return>", self._on_return)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._place()
        self.after(60, self._make_modal)

    # ── Building blocks ──────────────────────────────────────────────────────
    def _button(self, parent, text, style, cb):
        common = dict(text=text, height=44, corner_radius=8, font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD),
                      command=lambda c=cb: c(self) if c else self.close())
        if style == "secondary":
            return ctk.CTkButton(parent, fg_color=_FIELD_BG, hover_color="#F1F5F9", border_width=1,
                                 border_color=_FIELD_BD, text_color=Colors.PRIMARY, **common)
        color = Colors.DANGER if style == "danger" else Colors.PRIMARY
        hover = "#8E1515" if style == "danger" else Colors.PRIMARY_DARK
        return ctk.CTkButton(parent, fg_color=color, hover_color=hover, text_color=Colors.TEXT_WHITE, **common)

    def _add_field(self, parent, f: dict, wrap: int):
        key, kind = f["key"], f.get("kind", "entry")
        self._kinds[key] = kind
        ctk.CTkLabel(parent, text=f.get("label", ""), font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
                     text_color=_TITLE, anchor="w").pack(anchor="w", pady=(16, 6))
        value = str(f.get("value", "") or "")
        font = (Fonts.FAMILY, Fonts.SIZE_LG)
        if kind == "menu":
            values = list(f.get("values") or [])
            holder = ctk.CTkFrame(parent, height=44, corner_radius=8, border_width=1, border_color=_FIELD_BD,
                                  fg_color=_FIELD_BG)
            w = ctk.CTkComboBox(holder, values=values, height=40, corner_radius=7, border_width=0,
                                fg_color=_FIELD_BG, button_color=_FIELD_BG, button_hover_color="#F1F5F9",
                                text_color=Colors.TEXT_PRIMARY, font=font, dropdown_font=font, state="readonly")
            w.pack(fill="x", padx=2, pady=2)
            w.set(value or f.get("placeholder", ""))
            self._menu_placeholders[key] = f.get("placeholder", "")
        elif kind == "text":
            w = ctk.CTkTextbox(parent, height=f.get("height", 72), corner_radius=8, border_width=1,
                               border_color=_FIELD_BD, fg_color=_FIELD_BG, text_color=Colors.TEXT_PRIMARY,
                               font=font, wrap="word")
            w.insert("1.0", value)
        elif kind == "readonly":
            w = ctk.CTkFrame(parent, height=44, corner_radius=8, border_width=1, border_color=_FIELD_BD,
                             fg_color=_FIELD_BG)
            w.pack_propagate(False)
            ctk.CTkLabel(w, text=value, font=font, text_color=Colors.TEXT_PRIMARY, anchor="w").pack(
                side="left", padx=16)
            w._value = value
        else:
            w = ctk.CTkEntry(parent, height=44, corner_radius=8, border_width=1, border_color=_FIELD_BD,
                             fg_color=_FIELD_BG, text_color=Colors.TEXT_PRIMARY, font=font,
                             placeholder_text=f.get("placeholder", ""), placeholder_text_color="#64748B")
            if value:
                w.insert(0, value)
        frame = holder if kind == "menu" else w
        frame.pack(fill="x")
        self._inputs[key] = w
        self._frames[key] = frame
        err = ctk.CTkLabel(parent, text="", font=(Fonts.FAMILY, Fonts.SIZE_LG, Fonts.WEIGHT_BOLD),
                           text_color=_ERROR, anchor="w", justify="left", wraplength=wrap)
        self._errors[key] = err

    # ── Public API ───────────────────────────────────────────────────────────
    def get(self, key: str) -> str:
        w, kind = self._inputs[key], self._kinds[key]
        if kind == "text":
            return w.get("1.0", "end").strip()
        if kind == "readonly":
            return w._value
        val = w.get().strip()
        if kind == "menu" and val == self._menu_placeholders.get(key):
            return ""
        return val

    def set(self, key: str, value: str):
        w, kind = self._inputs[key], self._kinds[key]
        if kind == "text":
            w.delete("1.0", "end"); w.insert("1.0", value)
        elif kind == "menu":
            w.set(value)
        elif kind == "entry":
            w.delete(0, "end"); w.insert(0, value)

    def values(self) -> dict[str, str]:
        return {k: self.get(k) for k in self._inputs}

    def set_errors(self, errors: dict[str, str]):
        """Show red borders and plain-language hints under the given fields (empty dict clears)."""
        for key, frame in self._frames.items():
            msg = errors.get(key, "")
            lbl = self._errors[key]
            try:
                frame.configure(border_color=_ERROR if msg else _FIELD_BD)
            except Exception:
                pass
            if msg:
                lbl.configure(text=msg)
                lbl.pack(anchor="w", pady=(6, 0), after=frame)
            else:
                lbl.pack_forget()
        self._place()

    def set_header(self, title: str | None = None, subtitle: str | None = None):
        if title is not None:
            self._title_lbl.configure(text=title)
            self.title(title)
        if subtitle is not None:
            self._sub_lbl.configure(text=subtitle)

    def close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    # ── Window management ────────────────────────────────────────────────────
    def _on_return(self, event):
        try:
            if event.widget.winfo_class() == "Text":   # Enter adds a new line in multi-line fields
                return
        except Exception:
            pass
        if self._primary_cb:
            self._primary_cb(self)

    def _place(self):
        self.update_idletasks()
        h = self._body.winfo_reqheight() + 50
        try:
            rx, ry = self._root_win.winfo_rootx(), self._root_win.winfo_rooty()
            rw, rh = self._root_win.winfo_width(), self._root_win.winfo_height()
            x = rx + max(0, (rw - self._width) // 2)
            y = ry + max(0, (rh - h) // 2)
        except Exception:
            x, y = 200, 150
        self.geometry(f"{self._width}x{h}+{x}+{y}")

    def _make_modal(self):
        if not self.winfo_exists():
            return
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except Exception:
            # Window not viewable yet – try again shortly.
            self.after(100, self._make_modal)


# ── One-step helpers ─────────────────────────────────────────────────────────

def success_dialog(parent, *, overline: str, title: str, subtitle: str = "",
                   note: str = "Success · Saved to the school records on this computer.",
                   note_kind: str = "success", on_done=None, button: str = "Done") -> DesignDialog:
    def done(d):
        d.close()
        if on_done:
            on_done()
    return DesignDialog(parent, overline=overline, title=title, subtitle=subtitle, note=note,
                        note_kind=note_kind, buttons=[(button, "primary", done)])


def confirm_dialog(parent, *, overline: str, title: str, subtitle: str = "", note: str = "",
                   note_kind: str = "info", confirm_text: str = "Confirm", on_confirm=None,
                   cancel_text: str = "Cancel", danger: bool = False) -> DesignDialog:
    def ok(d):
        d.close()
        if on_confirm:
            on_confirm()
    return DesignDialog(parent, overline=overline, title=title, subtitle=subtitle, note=note,
                        note_kind=note_kind,
                        buttons=[(cancel_text, "secondary", None),
                                 (confirm_text, "danger" if danger else "primary", ok)])


def message_dialog(parent, *, overline: str, title: str, subtitle: str = "", note: str = "",
                   note_kind: str = "info", buttons=()) -> DesignDialog:
    """Recovery / information message. buttons: list of (text, style, callback-or-None)."""
    wrapped = []
    for text, style, cb in buttons:
        def run(d, cb=cb):
            d.close()
            if cb:
                cb()
        wrapped.append((text, style, run))
    return DesignDialog(parent, overline=overline, title=title, subtitle=subtitle, note=note,
                        note_kind=note_kind, buttons=wrapped)
