"""
Tema visual premium — Lucas Acrílicos PDV.
Paleta escura sofisticada com dourado da marca.
"""
import tkinter as tk
from tkinter import ttk
import sys


# ─────────────────────────────────────────────
#  Paleta de Cores — Premium Dark
# ─────────────────────────────────────────────
class Colors:
    # Backgrounds — hierarquia de profundidade
    BG_DARK    = "#0f1117"   # status bar / mais profundo
    BG_SIDEBAR = "#141620"   # sidebar
    BG_MAIN    = "#1a1d2e"   # conteúdo principal
    BG_CARD    = "#222640"   # cards e painéis
    BG_INPUT   = "#1e2235"   # campos de entrada
    BG_HOVER   = "#2a2f4a"   # hover state

    # Brand — dourado da Lucas Acrílicos
    BRAND_GOLD     = "#d4a843"
    BRAND_GOLD_DIM = "#a8842f"

    # Accent — roxo suave
    ACCENT       = "#6c5ce7"
    ACCENT_HOVER = "#5a4bd5"
    ACCENT_LIGHT = "#a29bfe"

    # Status
    SUCCESS      = "#00cec9"
    SUCCESS_DARK = "#0984e3"
    WARNING      = "#fdcb6e"
    ERROR        = "#d63031"
    ERROR_HOVER  = "#e74c3c"
    INFO         = "#74b9ff"

    # Text — hierarquia clara
    TEXT_PRIMARY   = "#f0f0f5"
    TEXT_SECONDARY = "#a0a4b8"
    TEXT_MUTED     = "#636882"
    TEXT_DARK      = "#1e293b"

    # Borders
    BORDER       = "#2d3154"
    BORDER_FOCUS = "#6c5ce7"

    # Payment buttons
    PAY_CASH   = "#00b894"
    PAY_PIX    = "#0984e3"
    PAY_DEBIT  = "#6c5ce7"
    PAY_CREDIT = "#e17055"
    PAY_BOLETO = "#636e72"

    # Treeview
    TREE_ROW_ODD  = "#1e2235"
    TREE_ROW_EVEN = "#1a1d2e"
    TREE_SELECTED  = "#6c5ce7"


class Fonts:
    """Fontes do sistema."""
    if sys.platform == "darwin":
        FAMILY = "SF Pro Display"
        FAMILY_MONO = "SF Mono"
    else:
        FAMILY = "Segoe UI"
        FAMILY_MONO = "Consolas"

    TITLE         = (FAMILY, 18, "bold")
    SUBTITLE      = (FAMILY, 13, "bold")
    BODY          = (FAMILY, 12)
    BODY_BOLD     = (FAMILY, 12, "bold")
    SMALL         = (FAMILY, 10)
    TINY          = (FAMILY, 9)
    VALUE_INPUT   = (FAMILY_MONO, 28, "bold")
    BUTTON        = (FAMILY, 11, "bold")
    BUTTON_BIG    = (FAMILY, 12, "bold")
    SIDEBAR       = (FAMILY, 12)
    SIDEBAR_ACTIVE = (FAMILY, 12, "bold")
    CARD_VALUE    = (FAMILY_MONO, 22, "bold")
    CARD_LABEL    = (FAMILY, 10)
    STATUS        = (FAMILY, 10)


def apply_styles(root: tk.Tk):
    """Aplica o tema premium escuro."""
    style = ttk.Style(root)

    try:
        style.theme_use("clam")
    except Exception:
        pass

    # ── Frame ──
    style.configure("TFrame", background=Colors.BG_MAIN)
    style.configure("Sidebar.TFrame", background=Colors.BG_SIDEBAR)
    style.configure("Card.TFrame", background=Colors.BG_CARD)

    # ── Label ──
    style.configure("TLabel",
                     background=Colors.BG_MAIN,
                     foreground=Colors.TEXT_PRIMARY,
                     font=Fonts.BODY)
    style.configure("Title.TLabel",
                     font=Fonts.TITLE,
                     foreground=Colors.TEXT_PRIMARY,
                     background=Colors.BG_MAIN)
    style.configure("Subtitle.TLabel",
                     font=Fonts.SUBTITLE,
                     foreground=Colors.TEXT_PRIMARY,
                     background=Colors.BG_MAIN)
    style.configure("Card.TLabel",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_PRIMARY)
    style.configure("CardValue.TLabel",
                     background=Colors.BG_CARD,
                     foreground=Colors.SUCCESS,
                     font=Fonts.CARD_VALUE)
    style.configure("CardLabel.TLabel",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_SECONDARY,
                     font=Fonts.CARD_LABEL)
    style.configure("StatusOK.TLabel",
                     background=Colors.BG_DARK,
                     foreground=Colors.SUCCESS,
                     font=Fonts.STATUS)
    style.configure("StatusError.TLabel",
                     background=Colors.BG_DARK,
                     foreground=Colors.ERROR,
                     font=Fonts.STATUS)
    style.configure("Muted.TLabel",
                     background=Colors.BG_MAIN,
                     foreground=Colors.TEXT_MUTED,
                     font=Fonts.SMALL)
    style.configure("Brand.TLabel",
                     background=Colors.BG_SIDEBAR,
                     foreground=Colors.BRAND_GOLD,
                     font=(Fonts.FAMILY, 14, "bold"))

    # ── Button ──
    style.configure("TButton",
                     background=Colors.ACCENT,
                     foreground="#ffffff",
                     font=Fonts.BUTTON,
                     borderwidth=0,
                     padding=(14, 7))
    style.map("TButton",
              background=[("active", Colors.ACCENT_HOVER), ("disabled", Colors.BORDER)],
              foreground=[("disabled", Colors.TEXT_MUTED)])

    style.configure("Accent.TButton",
                     background=Colors.ACCENT,
                     foreground="#ffffff",
                     font=Fonts.BUTTON,
                     padding=(14, 7))
    style.map("Accent.TButton",
              background=[("active", Colors.ACCENT_HOVER)])

    style.configure("Success.TButton",
                     background=Colors.SUCCESS_DARK,
                     foreground="#ffffff",
                     font=Fonts.BUTTON_BIG,
                     padding=(18, 10))
    style.map("Success.TButton",
              background=[("active", Colors.SUCCESS)])

    style.configure("Danger.TButton",
                     background=Colors.ERROR,
                     foreground="#ffffff",
                     font=Fonts.BUTTON,
                     padding=(14, 7))
    style.map("Danger.TButton",
              background=[("active", Colors.ERROR_HOVER)])

    style.configure("Filter.TButton",
                     background=Colors.BG_INPUT,
                     foreground=Colors.TEXT_SECONDARY,
                     font=Fonts.SMALL,
                     padding=(10, 5))
    style.map("Filter.TButton",
              background=[("active", Colors.ACCENT)],
              foreground=[("active", "#ffffff")])

    style.configure("FilterActive.TButton",
                     background=Colors.ACCENT,
                     foreground="#ffffff",
                     font=(Fonts.FAMILY, 10, "bold"),
                     padding=(10, 5))

    style.configure("Period.TButton",
                     background=Colors.BG_INPUT,
                     foreground=Colors.TEXT_SECONDARY,
                     font=Fonts.SMALL,
                     padding=(12, 5))
    style.map("Period.TButton",
              background=[("active", Colors.BG_HOVER), ("disabled", Colors.BORDER)],
              foreground=[("disabled", Colors.TEXT_MUTED)])

    style.configure("PeriodActive.TButton",
                     background=Colors.BRAND_GOLD,
                     foreground=Colors.TEXT_DARK,
                     font=(Fonts.FAMILY, 10, "bold"),
                     padding=(12, 5))

    # Payment buttons — rounded feel
    for name, color in [("Cash", Colors.PAY_CASH), ("Pix", Colors.PAY_PIX),
                         ("Debit", Colors.PAY_DEBIT), ("Credit", Colors.PAY_CREDIT),
                         ("Boleto", Colors.PAY_BOLETO)]:
        style.configure(f"{name}.TButton",
                         background=color,
                         foreground="#ffffff",
                         font=Fonts.BUTTON_BIG,
                         padding=(14, 10),
                         borderwidth=0)
        style.map(f"{name}.TButton",
                  background=[("active", color)])

        style.configure(f"{name}Active.TButton",
                         background="#ffffff",
                         foreground=color,
                         font=Fonts.BUTTON_BIG,
                         padding=(14, 10),
                         borderwidth=2)

    # ── Entry ──
    style.configure("TEntry",
                     fieldbackground=Colors.BG_INPUT,
                     foreground=Colors.TEXT_PRIMARY,
                     insertcolor=Colors.TEXT_PRIMARY,
                     borderwidth=1,
                     padding=(8, 5))
    style.map("TEntry",
              fieldbackground=[("focus", Colors.BG_HOVER)],
              bordercolor=[("focus", Colors.BORDER_FOCUS)])

    # ── Combobox ──
    style.configure("TCombobox",
                     fieldbackground=Colors.BG_INPUT,
                     background=Colors.BG_INPUT,
                     foreground=Colors.TEXT_PRIMARY,
                     arrowcolor=Colors.TEXT_SECONDARY,
                     borderwidth=1,
                     padding=(8, 5))
    style.map("TCombobox",
              fieldbackground=[("focus", Colors.BG_HOVER)],
              selectbackground=[("focus", Colors.ACCENT)])

    # ── Treeview ──
    style.configure("Treeview",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_PRIMARY,
                     fieldbackground=Colors.BG_CARD,
                     borderwidth=0,
                     font=Fonts.BODY,
                     rowheight=30)
    style.configure("Treeview.Heading",
                     background=Colors.BG_DARK,
                     foreground=Colors.TEXT_SECONDARY,
                     font=Fonts.BODY_BOLD,
                     borderwidth=0,
                     padding=(6, 5))
    style.map("Treeview",
              background=[("selected", Colors.TREE_SELECTED)],
              foreground=[("selected", "#ffffff")])
    style.map("Treeview.Heading",
              background=[("active", Colors.BG_INPUT)])

    # ── LabelFrame ──
    style.configure("TLabelframe",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_PRIMARY,
                     borderwidth=1,
                     relief="flat")
    style.configure("TLabelframe.Label",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_SECONDARY,
                     font=Fonts.BODY_BOLD)
    style.configure("Card.TLabelframe",
                     background=Colors.BG_CARD,
                     borderwidth=0)
    style.configure("Card.TLabelframe.Label",
                     background=Colors.BG_CARD,
                     foreground=Colors.BRAND_GOLD,
                     font=(Fonts.FAMILY, 11, "bold"))

    # ── Checkbutton ──
    style.configure("TCheckbutton",
                     background=Colors.BG_MAIN,
                     foreground=Colors.TEXT_PRIMARY,
                     font=Fonts.BODY)
    style.map("TCheckbutton",
              background=[("active", Colors.BG_MAIN)])
    style.configure("Card.TCheckbutton",
                     background=Colors.BG_CARD,
                     foreground=Colors.TEXT_PRIMARY)
    style.map("Card.TCheckbutton",
              background=[("active", Colors.BG_CARD)])

    # ── Separator ──
    style.configure("TSeparator", background=Colors.BORDER)

    # ── Scrollbar ──
    style.configure("Vertical.TScrollbar",
                     background=Colors.BG_CARD,
                     troughcolor=Colors.BG_MAIN,
                     borderwidth=0,
                     arrowsize=0)
    style.map("Vertical.TScrollbar",
              background=[("active", Colors.ACCENT)])

    # ── Progressbar ──
    style.configure("TProgressbar",
                     background=Colors.ACCENT,
                     troughcolor=Colors.BG_INPUT,
                     borderwidth=0)

    # Configure root
    root.configure(bg=Colors.BG_DARK)
    root.option_add("*TCombobox*Listbox.background", Colors.BG_INPUT)
    root.option_add("*TCombobox*Listbox.foreground", Colors.TEXT_PRIMARY)
    root.option_add("*TCombobox*Listbox.selectBackground", Colors.ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
    root.option_add("*TCombobox*Listbox.font", Fonts.BODY)
