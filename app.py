"""
Janela principal — Lucas Acrílicos PDV.
Sidebar premium + container central.
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
import os

from styles import Colors, Fonts, apply_styles
from database import init_database, check_db_status
from resource_path import resource_path

APP_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = resource_path("837db9fa-5d28-45ab-b294-4676fbc1f2a1.png")
SETTINGS_PASSWORD = "227464"


class PDVApp:
    """Aplicação principal do PDV."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Lucas Acrílicos — Sistema de Vendas")
        self.root.geometry("1400x820")
        self.root.minsize(1100, 700)

        apply_styles(self.root)
        init_database()

        self.current_screen_name = None
        self.screens = {}
        self.sidebar_buttons = {}
        self.sidebar_btn_frames = {}
        self._logo_image = None
        self._status_clear_job = None

        self._build_ui()
        self._bind_global_shortcuts()
        self.show_screen("quick_sale")

    def _build_ui(self):
        # ── Status Bar (topo) ──
        status_bar = tk.Frame(self.root, bg=Colors.BG_DARK, height=28)
        status_bar.pack(fill="x", side="top")
        status_bar.pack_propagate(False)

        db_ok = check_db_status()
        db_dot = "●" if db_ok else "●"
        db_fg = "#00cec9" if db_ok else Colors.ERROR
        tk.Label(status_bar, text=f"  {db_dot} Banco conectado", bg=Colors.BG_DARK,
                 fg=db_fg, font=(Fonts.FAMILY, 9)).pack(side="left", padx=(10, 20))

        tk.Label(status_bar,
                 text=datetime.now().strftime("%d/%m/%Y"),
                 bg=Colors.BG_DARK, fg=Colors.TEXT_MUTED,
                 font=(Fonts.FAMILY, 9)).pack(side="left")

        self.status_msg = tk.Label(
            status_bar, text="", bg=Colors.BG_DARK,
            fg=Colors.SUCCESS, font=(Fonts.FAMILY, 9), anchor="e"
        )
        self.status_msg.pack(side="right", padx=(0, 14), fill="x", expand=True)

        # ── Main container ──
        main = ttk.Frame(self.root, style="TFrame")
        main.pack(fill="both", expand=True)

        # ── Sidebar ──
        self.sidebar = tk.Frame(main, bg=Colors.BG_SIDEBAR, width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self._build_logo()
        self._build_menu()

        # ── Content ──
        self.content = ttk.Frame(main, style="TFrame")
        self.content.pack(side="left", fill="both", expand=True)

        self._init_screens()

    def _build_logo(self):
        """Logo + marca na sidebar."""
        logo_area = tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR)
        logo_area.pack(fill="x", padx=10, pady=(16, 8))

        # Logo image
        try:
            from PIL import Image, ImageTk
            if os.path.exists(LOGO_PATH):
                img = Image.open(LOGO_PATH)
                img = img.resize((64, 64), Image.LANCZOS)
                self._logo_image = ImageTk.PhotoImage(img)
                tk.Label(logo_area, image=self._logo_image,
                         bg=Colors.BG_SIDEBAR).pack(anchor="center", pady=(0, 6))
        except Exception as ex:
            print(f"⚠️ Logo: {ex}")
            tk.Label(logo_area, text="◆", bg=Colors.BG_SIDEBAR,
                     fg=Colors.BRAND_GOLD, font=(Fonts.FAMILY, 28)).pack(anchor="center")

        tk.Label(logo_area, text="LUCAS ACRÍLICOS", bg=Colors.BG_SIDEBAR,
                 fg=Colors.BRAND_GOLD, font=(Fonts.FAMILY, 12, "bold"),
                 anchor="center").pack(fill="x")
        tk.Label(logo_area, text="Sistema de Vendas", bg=Colors.BG_SIDEBAR,
                 fg=Colors.TEXT_MUTED, font=(Fonts.FAMILY, 9),
                 anchor="center").pack(fill="x", pady=(0, 4))

        # Separator — thin gold line
        tk.Frame(self.sidebar, bg=Colors.BRAND_GOLD_DIM, height=1).pack(
            fill="x", padx=20, pady=(4, 10))

    def _build_menu(self):
        """Menu items com active indicator."""
        items = [
            ("quick_sale", "➕", "Lançar Venda"),
            ("sales",      "📋", "Vendas"),
            ("dashboard",  "📊", "Dashboard"),
            ("reports",    "📄", "Relatórios"),
            ("settings",   "🔒", "Configurações"),
        ]

        for screen_name, icon, label in items:
            # Container with left border indicator
            outer = tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR)
            outer.pack(fill="x", pady=1)

            indicator = tk.Frame(outer, bg=Colors.BG_SIDEBAR, width=3)
            indicator.pack(side="left", fill="y")

            lbl = tk.Label(
                outer,
                text=f"  {icon}   {label}",
                anchor="w",
                bg=Colors.BG_SIDEBAR,
                fg=Colors.TEXT_SECONDARY,
                font=Fonts.SIDEBAR,
                padx=10,
                pady=9,
                cursor="hand2"
            )
            lbl.pack(side="left", fill="x", expand=True)
            
            # Click events
            lbl.bind("<Button-1>", lambda e, s=screen_name: self.show_screen(s))
            outer.bind("<Button-1>", lambda e, s=screen_name: self.show_screen(s))
            indicator.bind("<Button-1>", lambda e, s=screen_name: self.show_screen(s))

            self.sidebar_buttons[screen_name] = lbl
            self.sidebar_btn_frames[screen_name] = (outer, indicator)

            def on_enter(e, l=lbl, o=outer, sn=screen_name):
                if sn != self.current_screen_name:
                    l.configure(bg=Colors.BG_HOVER, fg="#ffffff")
                    o.configure(bg=Colors.BG_HOVER)

            def on_leave(e, l=lbl, o=outer, sn=screen_name):
                if sn != self.current_screen_name:
                    l.configure(bg=Colors.BG_SIDEBAR, fg=Colors.TEXT_SECONDARY)
                    o.configure(bg=Colors.BG_SIDEBAR)

            lbl.bind("<Enter>", on_enter)
            lbl.bind("<Leave>", on_leave)
            outer.bind("<Enter>", on_enter)
            outer.bind("<Leave>", on_leave)

        # Spacer + version
        tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR).pack(fill="both", expand=True)

        # Shortcuts help
        help_frame = tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR)
        help_frame.pack(fill="x", padx=14, pady=(0, 6))
        shortcuts = "Ctrl+N  Venda\nCtrl+F  Vendas\nCtrl+D  Dash\nCtrl+R  Relat."
        tk.Label(help_frame, text="⌨️ Atalhos", bg=Colors.BG_SIDEBAR,
                 fg=Colors.TEXT_MUTED, font=(Fonts.FAMILY, 8, "bold"),
                 anchor="w").pack(anchor="w")
        tk.Label(help_frame, text=shortcuts, bg=Colors.BG_SIDEBAR,
                 fg=Colors.TEXT_MUTED, font=(Fonts.FAMILY, 8),
                 justify="left", anchor="w").pack(anchor="w")

        tk.Frame(self.sidebar, bg=Colors.BORDER, height=1).pack(fill="x", padx=16, pady=(6, 4))
        tk.Label(self.sidebar, text="v1.0.0",
                 bg=Colors.BG_SIDEBAR, fg=Colors.TEXT_MUTED,
                 font=(Fonts.FAMILY, 8)).pack(pady=(0, 8))

    def _init_screens(self):
        from screens.quick_sale import QuickSaleScreen
        from screens.sales_history import SalesHistoryScreen
        from screens.dashboard import DashboardScreen
        from screens.reports import ReportsScreen
        from screens.settings import SettingsScreen

        self.screens["quick_sale"] = QuickSaleScreen(self.content, self)
        self.screens["sales"] = SalesHistoryScreen(self.content, self)
        self.screens["dashboard"] = DashboardScreen(self.content, self)
        self.screens["reports"] = ReportsScreen(self.content, self)
        self.screens["settings"] = SettingsScreen(self.content, self)

    # ─────────────────────────────────────────────
    #  Navegação
    # ─────────────────────────────────────────────
    def show_screen(self, screen_name: str):
        if screen_name == "settings":
            if not self._check_settings_password():
                return

        # Ocultar tela atual
        if self.current_screen_name and self.current_screen_name in self.screens:
            self.screens[self.current_screen_name].pack_forget()
            if hasattr(self.screens[self.current_screen_name], "on_hide"):
                self.screens[self.current_screen_name].on_hide()

        # Atualizar sidebar — active indicator
        for name, btn in self.sidebar_buttons.items():
            outer, indicator = self.sidebar_btn_frames[name]
            if name == screen_name:
                btn.configure(bg=Colors.BG_CARD, fg=Colors.BRAND_GOLD,
                              font=Fonts.SIDEBAR_ACTIVE)
                indicator.configure(bg=Colors.BRAND_GOLD)
            else:
                btn.configure(bg=Colors.BG_SIDEBAR, fg=Colors.TEXT_SECONDARY,
                              font=Fonts.SIDEBAR)
                indicator.configure(bg=Colors.BG_SIDEBAR)

        # Mostrar nova tela
        self.current_screen_name = screen_name
        if screen_name in self.screens:
            self.screens[screen_name].pack(fill="both", expand=True)
            if hasattr(self.screens[screen_name], "on_show"):
                self.screens[screen_name].on_show()

    # ─────────────────────────────────────────────
    #  Senha
    # ─────────────────────────────────────────────
    def _check_settings_password(self) -> bool:
        dialog = tk.Toplevel(self.root)
        dialog.title("Acesso Restrito")
        dialog.configure(bg=Colors.BG_CARD)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.overrideredirect(False)

        dw, dh = 400, 250
        dialog.geometry(f"{dw}x{dh}")
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dw // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dh // 2)
        dialog.geometry(f"{dw}x{dh}+{x}+{y}")

        result = {"ok": False}

        # Top accent bar
        tk.Frame(dialog, bg=Colors.BRAND_GOLD, height=3).pack(fill="x")

        body = tk.Frame(dialog, bg=Colors.BG_CARD)
        body.pack(fill="both", expand=True, padx=28, pady=20)

        tk.Label(body, text="🔒  Acesso Restrito", bg=Colors.BG_CARD,
                 fg=Colors.TEXT_PRIMARY, font=(Fonts.FAMILY, 16, "bold")).pack(
            anchor="w", pady=(0, 4))
        tk.Label(body, text="Digite a senha para acessar as configurações.",
                 bg=Colors.BG_CARD, fg=Colors.TEXT_MUTED, font=Fonts.SMALL,
                 anchor="w").pack(anchor="w", pady=(0, 14))

        pwd_var = tk.StringVar()
        pwd_entry = tk.Entry(
            body, textvariable=pwd_var, show="●",
            font=(Fonts.FAMILY, 14), bg=Colors.BG_INPUT, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY, relief="flat",
            highlightthickness=2, highlightbackground=Colors.BORDER,
            highlightcolor=Colors.BRAND_GOLD
        )
        pwd_entry.pack(fill="x", ipady=8, pady=(0, 6))
        pwd_entry.focus_set()

        status_lbl = tk.Label(body, text="", bg=Colors.BG_CARD,
                              fg=Colors.ERROR, font=Fonts.SMALL)
        status_lbl.pack(anchor="w", pady=(0, 10))

        def check():
            if pwd_var.get() == SETTINGS_PASSWORD:
                result["ok"] = True
                dialog.destroy()
            else:
                status_lbl.configure(text="✕  Senha incorreta")
                pwd_var.set("")
                pwd_entry.focus_set()

        btns = tk.Frame(body, bg=Colors.BG_CARD)
        btns.pack(fill="x")

        tk.Button(btns, text="Entrar", bg=Colors.BRAND_GOLD, fg="#1a1a1a",
                  font=Fonts.BUTTON, relief="flat", padx=20, pady=7,
                  cursor="hand2", command=check
                  ).pack(side="left", fill="x", expand=True, padx=(0, 5))

        tk.Button(btns, text="Cancelar", bg=Colors.BG_INPUT, fg=Colors.TEXT_SECONDARY,
                  font=Fonts.BUTTON, relief="flat", padx=20, pady=7,
                  cursor="hand2", command=dialog.destroy
                  ).pack(side="left", fill="x", expand=True, padx=(5, 0))

        pwd_entry.bind("<Return>", lambda e: check())
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        dialog.wait_window()
        return result["ok"]

    # ─────────────────────────────────────────────
    #  Status + shortcuts
    # ─────────────────────────────────────────────
    def set_status(self, message: str, status_type: str = "ok"):
        color = Colors.SUCCESS if status_type == "ok" else Colors.ERROR
        if self._status_clear_job:
            try:
                self.root.after_cancel(self._status_clear_job)
            except Exception:
                pass
            self._status_clear_job = None
        self.status_msg.configure(text=message, fg=color)
        def clear_message():
            self.status_msg.configure(text="")
            self._status_clear_job = None
        self._status_clear_job = self.root.after(8000, clear_message)

    def _bind_global_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.show_screen("quick_sale"))
        self.root.bind("<Control-f>", lambda e: self.show_screen("sales"))
        self.root.bind("<Control-d>", lambda e: self.show_screen("dashboard"))
        self.root.bind("<Control-r>", lambda e: self.show_screen("reports"))
        self.root.bind("<Control-s>", lambda e: self.show_screen("settings"))
