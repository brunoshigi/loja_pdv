"""
Dashboard com cards de resumo e gráfico de barras em Canvas.
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta

from dao import SaleDAO

from utils import format_currency
from styles import Colors, Fonts
from date_picker import DateEntry


class DashboardScreen(ttk.Frame):
    """Tela de dashboard."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._auto_refresh_id = None
        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Header ──
        header = ttk.Frame(main, style="TFrame")
        header.pack(fill="x", pady=(0, 10))
        ttk.Label(header, text="📈 Dashboard", style="Title.TLabel").pack(side="left")

        ttk.Button(header, text="🔄 Atualizar", style="Accent.TButton",
                   command=self._refresh_data).pack(side="right")

        self.last_update_lbl = ttk.Label(header, text="", style="Muted.TLabel")
        self.last_update_lbl.pack(side="right", padx=(0, 12))

        # ── Filtros ──
        filter_frame = ttk.Frame(main, style="TFrame")
        filter_frame.pack(fill="x", pady=(0, 20))

        ttk.Label(filter_frame, text="📅 Período:", style="TLabel").pack(side="left", padx=(0, 8))

        self.report_period = tk.StringVar(value="mes")
        self.period_buttons = {}
        
        for text, val in [("Hoje", "hoje"), ("Semana", "semana"),
                           ("Mês", "mes"), ("Ano", "ano")]:
            btn = ttk.Button(filter_frame, text=text, style="Period.TButton",
                             command=lambda v=val: self._set_period(v))
            btn.pack(side="left", padx=(0, 4))
            self.period_buttons[val] = btn

        ttk.Label(filter_frame, text="  Personalizado: ", style="TLabel").pack(side="left", padx=(16, 4))
        
        # Datas iniciais padrao (mes atual)
        now = datetime.now()
        start = datetime(now.year, now.month, 1)
        
        self.date_from = DateEntry(filter_frame, initial_date=start, width=10, command=self._on_custom_date)
        self.date_from.pack(side="left", padx=(0, 4))
        
        ttk.Label(filter_frame, text="até", style="TLabel").pack(side="left", padx=(0, 4))
        
        self.date_to = DateEntry(filter_frame, initial_date=now, width=10, command=self._on_custom_date)
        self.date_to.pack(side="left")
        
        self._update_period_button_styles()

        # ── Cards ──
        cards_frame = ttk.Frame(main, style="TFrame")
        cards_frame.pack(fill="x", pady=(0, 20))
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self.card_today = self._create_card(cards_frame, "💰 Hoje", "R$ 0,00", 0, 0)
        self.card_week = self._create_card(cards_frame, "📆 Semana", "R$ 0,00", 0, 1)
        self.card_month = self._create_card(cards_frame, "🗓️ Mês", "R$ 0,00", 0, 2)
        self.card_ticket = self._create_card(cards_frame, "🧾 Ticket Médio", "R$ 0,00", 0, 3)

        # ── Second row: count cards ──
        cards2_frame = ttk.Frame(main, style="TFrame")
        cards2_frame.pack(fill="x", pady=(0, 20))
        cards2_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self.card_today_count = self._create_card(cards2_frame, "🧾 Vendas Hoje", "0", 0, 0,
                                                   value_color=Colors.TEXT_PRIMARY)
        self.card_week_count = self._create_card(cards2_frame, "📋 Vendas Semana", "0", 0, 1,
                                                  value_color=Colors.TEXT_PRIMARY)
        self.card_month_count = self._create_card(cards2_frame, "📊 Vendas Mês", "0", 0, 2,
                                                   value_color=Colors.TEXT_PRIMARY)
        self.card_best = self._create_card(cards2_frame, "⭐ Melhor Vendedor", "-", 0, 3,
                                            value_color=Colors.WARNING)

        # ── Content area: chart + ranking ──
        content = ttk.Frame(main, style="TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # Gráfico
        chart_lf = ttk.LabelFrame(content, text="📊 Últimos 7 Dias", style="Card.TLabelframe")
        chart_lf.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.chart_canvas = tk.Canvas(
            chart_lf, bg=Colors.BG_CARD, highlightthickness=0
        )
        self.chart_canvas.pack(fill="both", expand=True, padx=10, pady=10)

        # Ranking
        rank_lf = ttk.LabelFrame(content, text="🏆 Ranking do Mês", style="Card.TLabelframe")
        rank_lf.grid(row=0, column=1, sticky="nsew")

        self.ranking_frame = ttk.Frame(rank_lf, style="Card.TFrame")
        self.ranking_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def _create_card(self, parent, title, initial_value, row, col, value_color=None):
        """Cria um card de resumo."""
        card = ttk.Frame(parent, style="Card.TFrame")
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        inner = ttk.Frame(card, style="Card.TFrame")
        inner.pack(fill="both", expand=True, padx=16, pady=14)

        label = ttk.Label(inner, text=title, style="CardLabel.TLabel")
        label.pack(anchor="w")

        value_lbl = ttk.Label(inner, text=initial_value, style="CardValue.TLabel")
        if value_color:
            value_lbl.configure(foreground=value_color)
        value_lbl.pack(anchor="w", pady=(4, 0))

        return value_lbl

    def _set_period(self, period):
        self.report_period.set(period)
        self._update_period_button_styles()
        
        now = datetime.now()
        end_dt = now
        
        if period == "hoje":
            start_dt = now
        elif period == "semana":
            start_dt = now - timedelta(days=now.weekday())
        elif period == "mes":
            start_dt = datetime(now.year, now.month, 1)
        elif period == "ano":
            start_dt = datetime(now.year, 1, 1)
        else:
            return
            
        self.date_from.set_date(start_dt)
        self.date_to.set_date(end_dt)
        self._refresh_data()

    def _on_custom_date(self):
        self.report_period.set("custom")
        self._update_period_button_styles()
        self._refresh_data()

    def _update_period_button_styles(self):
        active = self.report_period.get()
        for key, btn in self.period_buttons.items():
            btn.configure(style="PeriodActive.TButton" if key == active else "Period.TButton")

    def _refresh_data(self):
        """Atualiza todos os dados do dashboard usando o período selecionado."""
        now = datetime.now()
        
        date_from = self.date_from.get_db_date()
        date_to = self.date_to.get_db_date()

        # Usar o mesmo range selecionado para os totais do período "Atual"
        current_totals = SaleDAO.get_totals(date_from=date_from, date_to=date_to)
        
        # Fixed quick stats ignoring selection to match old behavior
        today = now.strftime("%Y-%m-%d")
        week_start = (now - timedelta(days=now.weekday())).strftime("%Y-%m-%d")
        month_start = now.strftime("%Y-%m-01")

        today_totals = SaleDAO.get_totals(date_from=today, date_to=today)
        week_totals = SaleDAO.get_totals(date_from=week_start, date_to=today)
        month_totals = SaleDAO.get_totals(date_from=month_start, date_to=today)

        self.card_today.configure(text=format_currency(today_totals["total"]))
        self.card_week.configure(text=format_currency(week_totals["total"]))
        self.card_month.configure(text=format_currency(month_totals["total"]))
        self.card_ticket.configure(text=format_currency(current_totals["avg"]))

        self.card_today_count.configure(text=str(today_totals["count"]))
        self.card_week_count.configure(text=str(week_totals["count"]))
        self.card_month_count.configure(text=str(month_totals["count"]))

        # Ranking do período
        ranking = SaleDAO.get_seller_ranking(date_from=date_from, date_to=date_to, limit=5)
        self._update_ranking(ranking)
        
        rank_text = f"🏆 Ranking ({self.date_from.get_date().strftime('%d/%m')} - {self.date_to.get_date().strftime('%d/%m')})"
        self.ranking_frame.master.configure(text=rank_text)
        if ranking:
            self.card_best.configure(text=f"{ranking[0]['emoji']} {ranking[0]['name']}")
        else:
            self.card_best.configure(text="-")

        # Gráfico do período
        daily = SaleDAO.get_daily_totals(date_from=date_from, date_to=date_to)
        
        chart_text = f"📊 Desempenho Diário ({self.date_from.get_date().strftime('%d/%m')} - {self.date_to.get_date().strftime('%d/%m')})"
        self.chart_canvas.master.configure(text=chart_text)
        
        self.after(50, lambda: self._draw_chart(daily))

        self.last_update_lbl.configure(
            text=f"Atualizado: {now.strftime('%H:%M:%S')}"
        )

    def _update_ranking(self, ranking):
        """Atualiza ranking de vendedores."""
        for w in self.ranking_frame.winfo_children():
            w.destroy()

        if not ranking:
            ttk.Label(self.ranking_frame, text="Nenhuma venda no período",
                      style="Card.TLabel").pack(pady=20)
            return

        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
        for i, r in enumerate(ranking):
            row = ttk.Frame(self.ranking_frame, style="Card.TFrame")
            row.pack(fill="x", pady=4)

            medal = medals[i] if i < len(medals) else f"{i + 1}."
            ttk.Label(row, text=f"{medal} {r['emoji']} {r['name']}",
                      style="Card.TLabel", font=Fonts.BODY_BOLD).pack(side="left")
            ttk.Label(row, text=format_currency(r["total"]),
                      style="Card.TLabel",
                      foreground=Colors.SUCCESS,
                      font=Fonts.BODY_BOLD).pack(side="right")

            count_lbl = ttk.Label(row, text=f"({r['count']} vendas)",
                                   style="Card.TLabel", font=Fonts.SMALL)
            count_lbl.configure(foreground=Colors.TEXT_MUTED)
            count_lbl.pack(side="right", padx=(0, 8))

    def _draw_chart(self, daily_data):
        """Desenha gráfico de barras em Canvas."""
        c = self.chart_canvas
        c.delete("all")

        w = c.winfo_width()
        h = c.winfo_height()

        if w < 50 or h < 50:
            # Canvas ainda não renderizou, retry
            self.after(100, lambda: self._draw_chart(daily_data))
            return

        if not daily_data:
            c.create_text(w // 2, h // 2, text="Sem dados no período",
                          fill=Colors.TEXT_MUTED, font=Fonts.BODY)
            return

        # Paddings
        pad_left = 80
        pad_right = 20
        pad_top = 20
        pad_bottom = 50

        chart_w = w - pad_left - pad_right
        chart_h = h - pad_top - pad_bottom

        max_val = max(d["total"] for d in daily_data) if daily_data else 1
        if max_val == 0:
            max_val = 1

        n = len(daily_data)
        bar_gap = 8
        bar_width = max(20, (chart_w - bar_gap * (n + 1)) // n)

        # Grid lines
        for i in range(5):
            y = pad_top + chart_h * i / 4
            c.create_line(pad_left, y, w - pad_right, y,
                          fill=Colors.BORDER, dash=(2, 4))
            val = max_val * (4 - i) / 4
            c.create_text(pad_left - 8, y, text=format_currency(val),
                          anchor="e", fill=Colors.TEXT_MUTED, font=Fonts.TINY)

        # Bars
        colors_gradient = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#7c3aed", "#6d28d9", "#5b21b6"]

        for i, d in enumerate(daily_data):
            x = pad_left + bar_gap + i * (bar_width + bar_gap)
            bar_h = (d["total"] / max_val) * chart_h
            y_top = pad_top + chart_h - bar_h
            y_bottom = pad_top + chart_h

            color = colors_gradient[i % len(colors_gradient)]

            # Bar
            c.create_rectangle(x, y_top, x + bar_width, y_bottom,
                               fill=color, outline="", width=0)

            # Rounded top (simulate with small oval)
            if bar_h > 6:
                c.create_rectangle(x, y_top, x + bar_width, y_top + 4,
                                   fill=color, outline="")

            # Value on top
            c.create_text(x + bar_width // 2, y_top - 10,
                          text=format_currency(d["total"]),
                          fill=Colors.TEXT_PRIMARY, font=Fonts.TINY)

            # Date label
            try:
                dt = datetime.strptime(d["day"], "%Y-%m-%d")
                day_label = dt.strftime("%d/%m")
            except (ValueError, TypeError):
                day_label = d["day"]

            c.create_text(x + bar_width // 2, y_bottom + 16,
                          text=day_label, fill=Colors.TEXT_SECONDARY, font=Fonts.SMALL)

            # Count below date
            c.create_text(x + bar_width // 2, y_bottom + 32,
                          text=f"{d['count']}v", fill=Colors.TEXT_MUTED, font=Fonts.TINY)

        # Base line
        c.create_line(pad_left, pad_top + chart_h, w - pad_right, pad_top + chart_h,
                      fill=Colors.BORDER, width=1)

    def on_show(self):
        """Chamado quando a tela é exibida."""
        self._refresh_data()
        self._start_auto_refresh()

    def on_hide(self):
        """Chamado quando a tela é ocultada."""
        self._stop_auto_refresh()

    def _start_auto_refresh(self):
        """Auto-refresh a cada 60 segundos."""
        self._stop_auto_refresh()

        def tick():
            self._refresh_data()
            self._auto_refresh_id = self.after(60000, tick)

        self._auto_refresh_id = self.after(60000, tick)

    def _stop_auto_refresh(self):
        if self._auto_refresh_id:
            self.after_cancel(self._auto_refresh_id)
            self._auto_refresh_id = None
