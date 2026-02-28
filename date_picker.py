"""
Widget Customizado de Calendário (DatePicker) para Tkinter.
Sem dependências externas.
"""
import tkinter as tk
from tkinter import ttk
import calendar
from datetime import datetime

from styles import Colors, Fonts


class DatePicker(tk.Toplevel):
    """Popup com calendário para selecionar uma data."""

    def __init__(self, parent, initial_date=None, on_select=None):
        super().__init__(parent)
        self.on_select = on_select
        
        self.title("Selecionar Data")
        self.configure(bg=Colors.BG_CARD)
        self.resizable(False, False)
        self.overrideredirect(True) # Sem bordas nativas da janela
        
        # Posição do popup logo abaixo do parent
        x = parent.winfo_rootx()
        y = parent.winfo_rooty() + parent.winfo_height()
        self.geometry(f"+{x}+{y}")
        
        # Make modal-like
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        
        self.current_date = initial_date if initial_date else datetime.now()
        self.view_month = self.current_date.month
        self.view_year = self.current_date.year
        
        self._build_ui()
        
        # Bind events
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Escape>", lambda e: self.destroy())
        
        # Focus to catch FocusOut
        self.focus_set()

    def _build_ui(self):
        # Container principal com borda sutil
        main = tk.Frame(self, bg=Colors.BG_CARD, highlightthickness=1, highlightbackground=Colors.BORDER)
        main.pack(fill="both", expand=True)
        
        # Destaque superior amarelo
        tk.Frame(main, bg=Colors.BRAND_GOLD, height=3).pack(fill="x")
        
        # Header (Mês/Ano e setas de navegação)
        header = tk.Frame(main, bg=Colors.BG_CARD)
        header.pack(fill="x", padx=10, pady=10)
        
        btn_prev = ttk.Button(header, text="<", style="Filter.TButton", width=3, command=self._prev_month)
        btn_prev.pack(side="left")
        
        self.lbl_month_year = tk.Label(
            header, text="", bg=Colors.BG_CARD, fg=Colors.BRAND_GOLD, 
            font=(Fonts.FAMILY, 11, "bold")
        )
        self.lbl_month_year.pack(side="left", fill="x", expand=True)
        
        btn_next = ttk.Button(header, text=">", style="Filter.TButton", width=3, command=self._next_month)
        btn_next.pack(side="right")
        
        # Separator header
        tk.Frame(main, bg=Colors.BORDER, height=1).pack(fill="x", padx=10, pady=(0, 5))
        
        # Dias da semana (D, S, T, Q, Q, S, S)
        days_frame = tk.Frame(main, bg=Colors.BG_CARD)
        days_frame.pack(fill="x", padx=10)
        
        days_of_week = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
        for i, day in enumerate(days_of_week):
            fg_color = Colors.ERROR if i == 0 else Colors.TEXT_SECONDARY
            tk.Label(
                days_frame, text=day, bg=Colors.BG_CARD, fg=fg_color, 
                font=(Fonts.FAMILY, 9, "bold"), width=4
            ).grid(row=0, column=i, padx=2, pady=2)
            
        # Grid do calendário
        self.calendar_frame = tk.Frame(main, bg=Colors.BG_CARD)
        self.calendar_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self._update_calendar()

    def _update_calendar(self):
        # Atualiza a label do cabeçalho
        months = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", 
                  "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        self.lbl_month_year.config(text=f"{months[self.view_month - 1]} {self.view_year}")
        
        # Limpa dias antigos
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
            
        # Calcula dados do mês (calendário americano para começar no Domingo: firstweekday=6)
        cal = calendar.Calendar(firstweekday=6)
        month_days = cal.monthdayscalendar(self.view_year, self.view_month)
        
        today = datetime.now()
        
        for row, week in enumerate(month_days):
            for col, day in enumerate(week):
                if day != 0:
                    # Checagens para estilo (hoje, data selecionada, domingos)
                    is_today = (day == today.day and self.view_month == today.month and self.view_year == today.year)
                    is_selected = (day == self.current_date.day and self.view_month == self.current_date.month and self.view_year == self.current_date.year)
                    is_sunday = col == 0
                    
                    bg_color = Colors.BG_CARD
                    fg_color = Colors.TEXT_PRIMARY
                    font_style = Fonts.SMALL
                    
                    if is_selected:
                        bg_color = Colors.ACCENT
                        fg_color = "#ffffff"
                        font_style = (Fonts.FAMILY, 10, "bold")
                    elif is_today:
                        bg_color = Colors.BG_INPUT
                        fg_color = Colors.SUCCESS
                        font_style = (Fonts.FAMILY, 10, "bold")
                    elif is_sunday:
                        fg_color = Colors.ERROR
                        
                    btn = tk.Label(
                        self.calendar_frame, text=str(day), bg=bg_color, fg=fg_color,
                        font=font_style, width=3, height=1, cursor="hand2"
                    )
                    
                    # Usar closure manual ou lambda com preenchimento default para bind
                    btn.bind("<Button-1>", lambda e, d=day: self._select_day(d))
                    btn.bind("<Enter>", lambda e, w=btn, d=day, sel=is_selected: self._on_day_enter(w, sel))
                    btn.bind("<Leave>", lambda e, w=btn, d=day, bg=bg_color: self._on_day_leave(w, bg))
                    
                    btn.grid(row=row, column=col, padx=2, pady=2)

    def _on_day_enter(self, widget, is_selected):
        if not is_selected:
            widget.config(bg=Colors.BG_HOVER)

    def _on_day_leave(self, widget, original_bg):
        widget.config(bg=original_bg)

    def _select_day(self, day):
        try:
            selected = datetime(self.view_year, self.view_month, day)
            if self.on_select:
                self.on_select(selected)
            self.destroy()
        except ValueError:
            pass # Invalid day (should not happen with calendar logic)

    def _prev_month(self):
        self.view_month -= 1
        if self.view_month < 1:
            self.view_month = 12
            self.view_year -= 1
        self._update_calendar()

    def _next_month(self):
        self.view_month += 1
        if self.view_month > 12:
            self.view_month = 1
            self.view_year += 1
        self._update_calendar()

    def _on_focus_out(self, event):
        # Destrói o popup se clicar fora dele
        if event.widget == self:
            x, y = self.winfo_pointerxy()
            widget_under_mouse = self.winfo_containing(x, y)
            if widget_under_mouse is None or not str(widget_under_mouse).startswith(str(self)):
                self.after(50, lambda: self.destroy() if self.winfo_exists() else None)


class DateEntry(ttk.Frame):
    """Entry falso que ao clicar abre o DatePicker."""
    
    def __init__(self, parent, initial_date=None, width=12, command=None, **kwargs):
        super().__init__(parent, style="TFrame", **kwargs)
        self.command = command
        
        self.current_date = initial_date if initial_date else datetime.now()
        
        # Campo de entry (readonly clickeable)
        self.var = tk.StringVar()
        self.update_var()
        
        self.entry = ttk.Entry(self, textvariable=self.var, font=Fonts.BODY, width=width, state="readonly", cursor="hand2")
        self.entry.pack(side="left", fill="both", expand=True)
        
        # Bind no click da entry
        self.entry.bind("<Button-1>", self._show_picker)
        
        # Ícone de calendário ao lado
        self.btn = tk.Button(
            self, text="📅", bg=Colors.BG_INPUT, fg=Colors.TEXT_PRIMARY,
            relief="flat", borderwidth=0, cursor="hand2", command=self._show_picker
        )
        self.btn.pack(side="right", fill="y")
        
        self.picker = None

    def update_var(self):
        self.var.set(self.current_date.strftime("%d/%m/%Y"))

    def get_date(self):
        return self.current_date

    def get_db_date(self):
        return self.current_date.strftime("%Y-%m-%d")

    def set_date(self, dt):
        self.current_date = dt
        self.update_var()

    def _show_picker(self, event=None):
        if self.picker and self.picker.winfo_exists():
            self.picker.destroy()
            self.picker = None
            return
            
        self.picker = DatePicker(self.entry, initial_date=self.current_date, on_select=self._on_date_selected)

    def _on_date_selected(self, date):
        self.set_date(date)
        if self.command:
            self.command()
