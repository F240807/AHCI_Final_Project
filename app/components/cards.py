"""
app/components/cards.py
Reusable card widgets – Blue & White theme.
MetricCard (with click drill-down support), AlertCard, QuickActionCard, SectionHeader, StatusBadge
"""

import customtkinter as ctk
from app.config import Colors, Fonts, Spacing, CARD_CORNER


class MetricCard(ctk.CTkFrame):
    """
    A stat/KPI card with drill-down click capability:
      ┌─────────────────────────────┐
      │  [top accent strip]         │
      │  [icon]   [title]           │
      │  [big value]                │
      │  [sub-label]   [trend]      │
      └─────────────────────────────┘
    """

    def __init__(
        self, parent,
        title:       str,
        value:       str,
        icon:        str  = "📊",
        sub_label:   str  = "",
        accent:      str  = Colors.PRIMARY,
        trend:       str  = "",
        trend_color: str  = Colors.SUCCESS,
        command           = None,
        value_size:  int  = 30,      # Figma KPI value: Inter ExtraBold 30 px
        accent_strip: bool = True,
        **kwargs
    ):
        super().__init__(
            parent,
            fg_color=Colors.BG_CARD,
            corner_radius=CARD_CORNER,
            border_width=1,
            border_color=Colors.BORDER,
            cursor="hand2" if command else "",
            **kwargs
        )
        self._accent = accent
        self._cmd = command
        self._value_size = value_size
        self._accent_strip = accent_strip
        self._build(title, value, icon, sub_label, accent, trend, trend_color)
        self._bind_events()

    def _build(self, title, value, icon, sub_label, accent, trend, trend_color):
        # Top accent strip
        if self._accent_strip:
            strip = ctk.CTkFrame(self, height=4, fg_color=accent, corner_radius=0)
            strip.pack(fill="x", side="top")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=Spacing.LG, pady=Spacing.LG)

        # Row 1: icon + title
        row1 = ctk.CTkFrame(body, fg_color="transparent")
        row1.pack(fill="x")

        icon_bg = ctk.CTkFrame(row1, width=38, height=38,
                                fg_color=self._alpha_color(accent),
                                corner_radius=8)
        icon_bg.pack(side="left")
        icon_bg.pack_propagate(False)
        ctk.CTkLabel(icon_bg, text=icon,
                     font=(Fonts.FAMILY, Fonts.SIZE_LG),
                     text_color=accent).pack(expand=True)

        ctk.CTkLabel(row1, text=title,
                     font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_SECONDARY,
                     anchor="w").pack(side="left", padx=(10, 0))

        if self._cmd:
            ctk.CTkLabel(row1, text="↗",
                         font=(Fonts.FAMILY, Fonts.SIZE_SM),
                         text_color=Colors.TEXT_MUTED).pack(side="right")

        # Row 2: big value
        ctk.CTkLabel(body, text=value,
                     font=(Fonts.FAMILY, self._value_size, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING,
                     anchor="w").pack(fill="x", pady=(8, 0))

        # Row 3: sub-label + trend (long labels wrap instead of colliding, as in Figma)
        row3 = ctk.CTkFrame(body, fg_color="transparent")
        row3.pack(fill="x", pady=(4, 0))
        row3.grid_columnconfigure(0, weight=1)
        if sub_label:
            ctk.CTkLabel(row3, text=sub_label,
                         font=(Fonts.FAMILY, Fonts.SIZE_SM),
                         text_color=Colors.TEXT_MUTED,
                         wraplength=130 if trend else 220, justify="left",
                         anchor="w").grid(row=0, column=0, sticky="w")
        if trend:
            ctk.CTkLabel(row3, text=trend,
                         font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                         text_color=trend_color,
                         wraplength=110, justify="right",
                         anchor="e").grid(row=0, column=1, sticky="e", padx=(6, 0))

    @staticmethod
    def _alpha_color(hex_color: str) -> str:
        """Return a very light tint of the given hex color."""
        mapping = {
            Colors.PRIMARY:       Colors.PRIMARY_LIGHT,
            Colors.SUCCESS:       Colors.SUCCESS_BG,
            Colors.WARNING:       Colors.WARNING_BG,
            Colors.DANGER:        Colors.DANGER_BG,
            Colors.INFO:          Colors.INFO_BG,
            Colors.ACCENT:        "#E0F2F1",
            Colors.PARENT_ACCENT: Colors.PARENT_BG,
        }
        return mapping.get(hex_color, Colors.BG_INPUT)

    def _bind_events(self):
        def on_enter(e):
            self.configure(border_color=self._accent, fg_color=Colors.BG_HOVER if self._cmd else Colors.BG_CARD)
        def on_leave(e):
            self.configure(border_color=Colors.BORDER, fg_color=Colors.BG_CARD)
        def on_click(e):
            if self._cmd:
                self._cmd()

        self._apply_bindings(self, on_enter, on_leave, on_click)

    def _apply_bindings(self, widget, on_enter, on_leave, on_click):
        widget.bind("<Enter>", on_enter, add="+")
        widget.bind("<Leave>", on_leave, add="+")
        if self._cmd:
            widget.bind("<Button-1>", on_click, add="+")
        for child in widget.winfo_children():
            self._apply_bindings(child, on_enter, on_leave, on_click)


class AlertCard(ctk.CTkFrame):
    """A warning / alert box with icon and message."""
    STYLES = {
        "warning": (Colors.WARNING, Colors.WARNING_BG, "⚠"),
        "danger":  (Colors.DANGER,  Colors.DANGER_BG,  "✕"),
        "success": (Colors.SUCCESS, Colors.SUCCESS_BG,  "✓"),
        "info":    (Colors.INFO,    Colors.INFO_BG,     "ℹ"),
    }

    def __init__(self, parent, title: str, message: str,
                 kind: str = "warning", **kwargs):
        accent, bg, icon = self.STYLES.get(kind, self.STYLES["info"])
        super().__init__(parent, fg_color=bg, corner_radius=CARD_CORNER,
                         border_width=1, border_color=accent, **kwargs)
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=10)

        head = ctk.CTkFrame(body, fg_color="transparent")
        head.pack(fill="x")
        ctk.CTkLabel(head, text=f"{icon}  {title}",
                     font=(Fonts.FAMILY, Fonts.SIZE_MD, Fonts.WEIGHT_BOLD),
                     text_color=accent).pack(side="left")
        ctk.CTkLabel(body, text=message,
                     font=(Fonts.FAMILY, Fonts.SIZE_SM),
                     text_color=Colors.TEXT_SECONDARY,
                     wraplength=340, anchor="w", justify="left").pack(fill="x", pady=(4, 0))


class QuickActionCard(ctk.CTkFrame):
    """A clickable action button styled as a card."""

    def __init__(self, parent, label: str, icon: str, command=None,
                 accent: str = Colors.PRIMARY, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_CARD,
                         corner_radius=CARD_CORNER,
                         border_width=1, border_color=Colors.BORDER,
                         cursor="hand2", **kwargs)
        self._accent = accent
        self._cmd = command

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(expand=True, pady=Spacing.LG, padx=Spacing.MD)

        # Icon circle
        icon_bg = ctk.CTkFrame(inner, width=46, height=46,
                                fg_color=MetricCard._alpha_color(accent),
                                corner_radius=23)
        icon_bg.pack()
        icon_bg.pack_propagate(False)
        ctk.CTkLabel(icon_bg, text=icon,
                     font=(Fonts.FAMILY, 18),
                     text_color=accent).pack(expand=True)

        ctk.CTkLabel(inner, text=label,
                     font=(Fonts.FAMILY, Fonts.SIZE_SM, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_PRIMARY).pack(pady=(8, 0))

        self._bind_events(self)

    def _bind_events(self, widget):
        widget.bind("<Button-1>", self._on_click, add="+")
        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        for child in widget.winfo_children():
            self._bind_events(child)

    def _on_click(self, e=None):
        if self._cmd:
            self._cmd()

    def _on_enter(self, e=None):
        self.configure(fg_color=Colors.BG_HOVER, border_color=self._accent)

    def _on_leave(self, e=None):
        self.configure(fg_color=Colors.BG_CARD, border_color=Colors.BORDER)


class SectionHeader(ctk.CTkFrame):
    """A clean section title with blue left accent bar."""

    def __init__(self, parent, title: str, subtitle: str = "",
                 right_widget=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", fill="y")

        # Blue left border accent
        ctk.CTkFrame(left, width=4, height=32,
                     fg_color=Colors.PRIMARY, corner_radius=2).pack(
            side="left", padx=(0, 10))

        text_col = ctk.CTkFrame(left, fg_color="transparent")
        text_col.pack(side="left")
        ctk.CTkLabel(text_col, text=title,
                     font=(Fonts.FAMILY, Fonts.SIZE_XL, Fonts.WEIGHT_BOLD),
                     text_color=Colors.TEXT_HEADING).pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(text_col, text=subtitle,
                         font=(Fonts.FAMILY, Fonts.SIZE_SM),
                         text_color=Colors.TEXT_MUTED).pack(anchor="w")

        if right_widget:
            right_widget.pack(side="right")


class StatusBadge(ctk.CTkLabel):
    """Colored status pill."""
    PRESETS = {
        "Active":   (Colors.SUCCESS_BG, Colors.SUCCESS),
        "Present":  (Colors.SUCCESS_BG, Colors.SUCCESS),
        "Absent":   (Colors.DANGER_BG,  Colors.DANGER),
        "Late":     (Colors.WARNING_BG, Colors.WARNING),
        "Leave":    (Colors.INFO_BG,    Colors.INFO),
        "On Leave": (Colors.WARNING_BG, Colors.WARNING),
        "Inactive": ("#F0F0F0",         Colors.TEXT_MUTED),
        "Good":     (Colors.SUCCESS_BG, Colors.SUCCESS),
        "Warning":  (Colors.WARNING_BG, Colors.WARNING),
        "Critical": (Colors.DANGER_BG,  Colors.DANGER),
        "A+":       (Colors.SUCCESS_BG, Colors.SUCCESS),
        "A":        (Colors.SUCCESS_BG, Colors.SUCCESS),
        "B+":       (Colors.INFO_BG,    Colors.INFO),
        "B":        (Colors.INFO_BG,    Colors.INFO),
        "C":        (Colors.WARNING_BG, Colors.WARNING),
        "F":        (Colors.DANGER_BG,  Colors.DANGER),
        "Open":     (Colors.INFO_BG,    Colors.INFO),
        "Resolved": (Colors.SUCCESS_BG, Colors.SUCCESS),
    }

    def __init__(self, parent, status: str, **kwargs):
        bg, fg = self.PRESETS.get(status, ("#F0F0F0", Colors.TEXT_MUTED))
        super().__init__(
            parent,
            text=f"  {status}  ",
            font=(Fonts.FAMILY, Fonts.SIZE_XS, Fonts.WEIGHT_BOLD),
            text_color=fg,
            fg_color=bg,
            corner_radius=12,
            **kwargs
        )