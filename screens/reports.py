"""
Tela de Relatórios com exportação em thread separada.
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import threading

from dao import SaleDAO, SellerDAO
from models import PAYMENT_METHODS
from utils import format_currency, format_datetime
from styles import Colors, Fonts
from date_picker import DateEntry


class ReportsScreen(ttk.Frame):
    """Tela de relatórios."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.period_buttons = {}
        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Header ──
        header = ttk.Frame(main, style="TFrame")
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text="📑 Relatórios", style="Title.TLabel").pack(side="left")

        # ── Filtros ──
        filter_frame = ttk.Frame(main, style="TFrame")
        filter_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(filter_frame, text="📅 Período:", style="TLabel").pack(side="left", padx=(0, 8))

        self.report_period = tk.StringVar(value="mes")
        for text, val in [("Hoje", "hoje"), ("Semana", "semana"),
                           ("Mês", "mes"), ("Ano", "ano")]:
            btn = ttk.Button(filter_frame, text=text, style="Period.TButton",
                             command=lambda v=val: self._set_period(v))
            btn.pack(side="left", padx=(0, 4))
            self.period_buttons[val] = btn

        ttk.Label(filter_frame, text="  Personalizado: ", style="TLabel").pack(side="left", padx=(16, 4))
        
        now = datetime.now()
        start = datetime(now.year, now.month, 1)
        
        self.date_from = DateEntry(filter_frame, initial_date=start, width=10, command=self._on_custom_date)
        self.date_from.pack(side="left", padx=(0, 4))
        
        ttk.Label(filter_frame, text="até", style="TLabel").pack(side="left", padx=(0, 4))
        
        self.date_to = DateEntry(filter_frame, initial_date=now, width=10, command=self._on_custom_date)
        self.date_to.pack(side="left")

        # Tipo de relatório
        ttk.Label(filter_frame, text="  📊 Tipo:", style="TLabel").pack(side="left", padx=(16, 8))
        self.report_type = tk.StringVar(value="geral")
        self.type_combo = ttk.Combobox(
            filter_frame, textvariable=self.report_type,
            values=["Geral", "Por Vendedor", "Por Pagamento", "Diário"],
            state="readonly", width=16, font=Fonts.SMALL
        )
        self.type_combo.pack(side="left", padx=(0, 12))
        self.type_combo.set("Geral")
        self.type_combo.bind("<<ComboboxSelected>>", lambda e: self._generate_report())

        ttk.Button(filter_frame, text="📤 Exportar Excel", style="Accent.TButton",
                   command=self._export_report).pack(side="right")
        ttk.Button(filter_frame, text="🔄 Gerar", style="Success.TButton",
                   command=self._generate_report).pack(side="right", padx=(0, 8))

        # ── Resumo Cards ──
        cards = ttk.Frame(main, style="TFrame")
        cards.pack(fill="x", pady=(0, 16))
        cards.columnconfigure((0, 1, 2, 3), weight=1)

        self.rpt_total = self._card(cards, "💰 Total", "R$ 0,00", 0)
        self.rpt_count = self._card(cards, "🧾 Vendas", "0", 1, Colors.TEXT_PRIMARY)
        self.rpt_avg = self._card(cards, "📊 Média", "R$ 0,00", 2)
        self.rpt_reversed = self._card(cards, "🔴 Estornos", "0", 3, Colors.ERROR)

        # ── Treeview ──
        tree_frame = ttk.Frame(main, style="TFrame")
        tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tree_frame, show="headings", selectmode="browse")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("odd", background=Colors.TREE_ROW_ODD)
        self.tree.tag_configure("even", background=Colors.TREE_ROW_EVEN)
        self.tree.tag_configure("total_row", background=Colors.ACCENT, foreground="#ffffff")
        self._update_period_button_styles()

    def _card(self, parent, title, initial, col, val_color=None):
        card = ttk.Frame(parent, style="Card.TFrame")
        card.grid(row=0, column=col, padx=5, pady=5, sticky="nsew")
        inner = ttk.Frame(card, style="Card.TFrame")
        inner.pack(fill="both", expand=True, padx=14, pady=10)
        ttk.Label(inner, text=title, style="CardLabel.TLabel").pack(anchor="w")
        lbl = ttk.Label(inner, text=initial, style="CardValue.TLabel")
        if val_color:
            lbl.configure(foreground=val_color)
        lbl.pack(anchor="w", pady=(2, 0))
        return lbl

    def _get_date_range(self):
        return self.date_from.get_db_date(), self.date_to.get_db_date()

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
        self._generate_report()

    def _on_custom_date(self):
        self.report_period.set("custom")
        self._update_period_button_styles()
        self._generate_report()

    def _update_period_button_styles(self):
        active = self.report_period.get()
        for key, btn in self.period_buttons.items():
            btn.configure(style="PeriodActive.TButton" if key == active else "Period.TButton")

    def _generate_report(self):
        """Gera o relatório baseado nos filtros selecionados."""
        report_type = self.type_combo.get()
        date_from, date_to = self._get_date_range()

        # Atualizar cards de resumo
        totals = SaleDAO.get_totals(date_from=date_from, date_to=date_to, status="ativo")
        reversed_totals = SaleDAO.get_totals(date_from=date_from, date_to=date_to, status="estornado")

        self.rpt_total.configure(text=format_currency(totals["total"]))
        self.rpt_count.configure(text=str(totals["count"]))
        self.rpt_avg.configure(text=format_currency(totals["avg"]))
        self.rpt_reversed.configure(text=str(reversed_totals["count"]))

        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        if report_type == "Por Vendedor":
            self._report_by_seller(date_from, date_to)
        elif report_type == "Por Pagamento":
            self._report_by_payment(date_from, date_to)
        elif report_type == "Diário":
            self._report_daily(date_from, date_to)
        else:
            self._report_general(date_from, date_to)

    def _report_general(self, date_from, date_to):
        """Relatório geral: lista todas vendas."""
        self.tree["columns"] = ("data", "vendedor", "pagamento", "valor", "status")
        self.tree.heading("data", text="📅 Data")
        self.tree.heading("vendedor", text="👤 Vendedor")
        self.tree.heading("pagamento", text="💳 Pagamento")
        self.tree.heading("valor", text="💰 Valor")
        self.tree.heading("status", text="📊 Status")

        self.tree.column("data", width=150, anchor="center")
        self.tree.column("vendedor", width=160)
        self.tree.column("pagamento", width=140)
        self.tree.column("valor", width=130, anchor="e")
        self.tree.column("status", width=80, anchor="center")

        sales, _ = SaleDAO.list_filtered(
            date_from=date_from, date_to=date_to, page=1, per_page=999
        )

        total = 0
        for i, s in enumerate(sales):
            pm = next((p["label"] for p in PAYMENT_METHODS if p["key"] == s.payment_method), s.payment_method)
            tag = "odd" if i % 2 == 0 else "even"
            self.tree.insert("", "end", values=(
                format_datetime(s.created_at),
                f"{s.seller_emoji} {s.seller_name}",
                pm,
                s.formatted_amount(),
                s.status_emoji()
            ), tags=(tag,))
            if s.status == "ativo":
                total += s.amount

        self.tree.insert("", "end", values=(
            "", "", "TOTAL", format_currency(total), ""
        ), tags=("total_row",))

    def _report_by_seller(self, date_from, date_to):
        """Relatório agrupado por vendedor."""
        self.tree["columns"] = ("vendedor", "vendas", "total", "media", "participacao")
        self.tree.heading("vendedor", text="👤 Vendedor")
        self.tree.heading("vendas", text="🧾 Vendas")
        self.tree.heading("total", text="💰 Total")
        self.tree.heading("media", text="📊 Média")
        self.tree.heading("participacao", text="📈 %")

        self.tree.column("vendedor", width=180)
        self.tree.column("vendas", width=100, anchor="center")
        self.tree.column("total", width=150, anchor="e")
        self.tree.column("media", width=130, anchor="e")
        self.tree.column("participacao", width=80, anchor="center")

        ranking = SaleDAO.get_seller_ranking(date_from=date_from, date_to=date_to, limit=50)
        grand_total = sum(r["total"] for r in ranking) if ranking else 1

        for i, r in enumerate(ranking):
            pct = (r["total"] / grand_total * 100) if grand_total > 0 else 0
            avg = r["total"] / r["count"] if r["count"] > 0 else 0
            tag = "odd" if i % 2 == 0 else "even"
            self.tree.insert("", "end", values=(
                f"{r['emoji']} {r['name']}",
                r["count"],
                format_currency(r["total"]),
                format_currency(avg),
                f"{pct:.1f}%"
            ), tags=(tag,))

        self.tree.insert("", "end", values=(
            "TOTAL",
            sum(r["count"] for r in ranking),
            format_currency(grand_total),
            "", ""
        ), tags=("total_row",))

    def _report_by_payment(self, date_from, date_to):
        """Relatório agrupado por forma de pagamento."""
        self.tree["columns"] = ("pagamento", "vendas", "total", "participacao")
        self.tree.heading("pagamento", text="💳 Pagamento")
        self.tree.heading("vendas", text="🧾 Vendas")
        self.tree.heading("total", text="💰 Total")
        self.tree.heading("participacao", text="📈 %")

        self.tree.column("pagamento", width=180)
        self.tree.column("vendas", width=100, anchor="center")
        self.tree.column("total", width=150, anchor="e")
        self.tree.column("participacao", width=80, anchor="center")

        breakdown = SaleDAO.get_payment_breakdown(date_from=date_from, date_to=date_to)
        grand_total = sum(b["total"] for b in breakdown) if breakdown else 1

        for i, b in enumerate(breakdown):
            pct = (b["total"] / grand_total * 100) if grand_total > 0 else 0
            pm_label = next((p["label"] for p in PAYMENT_METHODS if p["key"] == b["method"]),
                            b["method"])
            tag = "odd" if i % 2 == 0 else "even"
            self.tree.insert("", "end", values=(
                pm_label,
                b["count"],
                format_currency(b["total"]),
                f"{pct:.1f}%"
            ), tags=(tag,))

        self.tree.insert("", "end", values=(
            "TOTAL",
            sum(b["count"] for b in breakdown),
            format_currency(grand_total),
            "100%"
        ), tags=("total_row",))

    def _report_daily(self, date_from, date_to):
        """Relatório diário."""
        self.tree["columns"] = ("dia", "vendas", "total", "media")
        self.tree.heading("dia", text="📅 Dia")
        self.tree.heading("vendas", text="🧾 Vendas")
        self.tree.heading("total", text="💰 Total")
        self.tree.heading("media", text="📊 Média")

        self.tree.column("dia", width=140, anchor="center")
        self.tree.column("vendas", width=100, anchor="center")
        self.tree.column("total", width=150, anchor="e")
        self.tree.column("media", width=130, anchor="e")

        daily = SaleDAO.get_daily_totals(date_from=date_from, date_to=date_to)
        grand_total = 0
        grand_count = 0

        for i, d in enumerate(daily):
            avg = d["total"] / d["count"] if d["count"] > 0 else 0
            tag = "odd" if i % 2 == 0 else "even"
            try:
                dt = datetime.strptime(d["day"], "%Y-%m-%d")
                day_label = dt.strftime("%d/%m/%Y")
            except (ValueError, TypeError):
                day_label = d["day"]

            self.tree.insert("", "end", values=(
                day_label,
                d["count"],
                format_currency(d["total"]),
                format_currency(avg)
            ), tags=(tag,))
            grand_total += d["total"]
            grand_count += d["count"]

        self.tree.insert("", "end", values=(
            "TOTAL",
            grand_count,
            format_currency(grand_total),
            format_currency(grand_total / grand_count if grand_count else 0)
        ), tags=("total_row",))

    def _export_report(self):
        """Exporta relatório atual para Excel (em thread)."""
        self.app.set_status("⏳ Gerando relatório...", "ok")

        def do_export():
            try:
                import openpyxl
                from openpyxl.styles import Font, PatternFill, Alignment

                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Relatório"

                # Get tree data
                columns = self.tree["columns"]
                headers = [self.tree.heading(c)["text"] for c in columns]

                header_fill = PatternFill(start_color="7c3aed", end_color="7c3aed", fill_type="solid")
                header_font = Font(bold=True, color="FFFFFF", size=11)

                for col_idx, h in enumerate(headers, 1):
                    cell = ws.cell(row=1, column=col_idx, value=h)
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center")

                for row_idx, item in enumerate(self.tree.get_children(), 2):
                    values = self.tree.item(item)["values"]
                    for col_idx, val in enumerate(values, 1):
                        ws.cell(row=row_idx, column=col_idx, value=str(val))

                for col in ws.columns:
                    max_len = max(len(str(cell.value or "")) for cell in col)
                    ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

                import os
                from database import DB_DIR
                report_type = self.type_combo.get().lower().replace(" ", "_")
                filename = f"relatorio_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                filepath = os.path.join(DB_DIR, filename)
                wb.save(filepath)

                self.after(0, lambda: self.app.set_status(
                    f"✅ Relatório exportado: {filename}", "ok"))
            except ImportError:
                self.after(0, lambda: self.app.set_status(
                    "❌ Instale openpyxl: pip install openpyxl", "error"))
            except Exception as e:
                self.after(0, lambda: self.app.set_status(
                    f"❌ Erro: {str(e)}", "error"))

        threading.Thread(target=do_export, daemon=True).start()

    def on_show(self):
        """Chamado quando a tela é exibida."""
        self._generate_report()
