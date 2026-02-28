"""
Tela de Consulta de Vendas com filtros, paginação e ações.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import threading

from dao import SaleDAO, SellerDAO
from models import PAYMENT_METHODS, Sale
from utils import format_currency, format_datetime, parse_currency
from styles import Colors, Fonts
from date_picker import DateEntry
import tempfile
import webbrowser
import os


class SalesHistoryScreen(ttk.Frame):
    """Tela de consulta de vendas."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.current_page = 1
        self.per_page = 50
        self.total_records = 0
        self.sellers = []
        self.period_buttons = {}
        self._tree_sort_state = {}

        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Header ──
        header = ttk.Frame(main, style="TFrame")
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="🗂️ Vendas", style="Title.TLabel").pack(side="left")

        btn_export = ttk.Button(header, text="📤 Exportar Excel", style="Accent.TButton",
                                command=self._export_excel)
        btn_export.pack(side="right")

        # ── Filtros ──
        filter_frame = ttk.Frame(main, style="TFrame")
        filter_frame.pack(fill="x", pady=(0, 12))

        # Linha 1: Filtros rápidos de data
        date_quick = ttk.Frame(filter_frame, style="TFrame")
        date_quick.pack(fill="x", pady=(0, 6))

        ttk.Label(date_quick, text="📅 Período:", style="TLabel").pack(side="left", padx=(0, 8))

        self.active_period = tk.StringVar(value="hoje")
        for text, val in [("Hoje", "hoje"), ("Semana", "semana"),
                           ("Mês", "mes"), ("Tudo", "tudo")]:
            btn = ttk.Button(date_quick, text=text, style="Period.TButton",
                             command=lambda v=val: self._set_period(v))
            btn.pack(side="left", padx=(0, 4))
            self.period_buttons[val] = btn

        # Período customizado
        ttk.Label(date_quick, text="  De:", style="TLabel").pack(side="left", padx=(12, 4))
        
        now = datetime.now()
        start = datetime(now.year, now.month, 1)

        self.date_from = DateEntry(date_quick, initial_date=start, width=10, command=self._activate_custom_period)
        self.date_from.pack(side="left", padx=(0, 4))

        ttk.Label(date_quick, text="Até:", style="TLabel").pack(side="left", padx=(4, 4))
        self.date_to = DateEntry(date_quick, initial_date=now, width=10, command=self._activate_custom_period)
        self.date_to.pack(side="left", padx=(0, 8))

        ttk.Button(date_quick, text="🔍 Filtrar", style="Filter.TButton",
                   command=self._apply_filters).pack(side="left")
        ttk.Button(date_quick, text="Limpar", style="Filter.TButton",
                   command=self._clear_filters).pack(side="left", padx=(4, 0))

        # Linha 2: Filtros adicionais
        filter_row2 = ttk.Frame(filter_frame, style="TFrame")
        filter_row2.pack(fill="x", pady=(0, 0))

        ttk.Label(filter_row2, text="👤", style="TLabel").pack(side="left", padx=(0, 4))
        self.filter_seller_var = tk.StringVar(value="Todos")
        self.filter_seller_combo = ttk.Combobox(
            filter_row2, textvariable=self.filter_seller_var,
            state="readonly", width=18, font=Fonts.SMALL
        )
        self.filter_seller_combo.pack(side="left", padx=(0, 10))

        ttk.Label(filter_row2, text="💳", style="TLabel").pack(side="left", padx=(0, 4))
        self.filter_payment_var = tk.StringVar(value="Todos")
        self.filter_payment_combo = ttk.Combobox(
            filter_row2, textvariable=self.filter_payment_var,
            values=["Todos"] + [pm["label"] for pm in PAYMENT_METHODS],
            state="readonly", width=16, font=Fonts.SMALL
        )
        self.filter_payment_combo.pack(side="left", padx=(0, 10))
        self.filter_payment_combo.set("Todos")

        ttk.Label(filter_row2, text="📊", style="TLabel").pack(side="left", padx=(0, 4))
        self.filter_status_var = tk.StringVar(value="Todos")
        self.filter_status_combo = ttk.Combobox(
            filter_row2, textvariable=self.filter_status_var,
            values=["Todos", "✅ Ativo", "🔴 Estornado"],
            state="readonly", width=14, font=Fonts.SMALL
        )
        self.filter_status_combo.pack(side="left", padx=(0, 10))
        self.filter_status_combo.set("Todos")

        ttk.Label(filter_row2, text="📝", style="TLabel").pack(side="left", padx=(0, 4))
        self.filter_obs_var = tk.StringVar()
        self.filter_obs_entry = ttk.Entry(filter_row2, textvariable=self.filter_obs_var,
                                          width=20, font=Fonts.SMALL)
        self.filter_obs_entry.pack(side="left", padx=(0, 10))
        self.filter_obs_entry.bind("<Return>", lambda e: self._apply_filters())

        # Auto-filter on combobox change
        self.filter_seller_combo.bind("<<ComboboxSelected>>", lambda e: self._apply_filters())
        self.filter_payment_combo.bind("<<ComboboxSelected>>", lambda e: self._apply_filters())
        self.filter_status_combo.bind("<<ComboboxSelected>>", lambda e: self._apply_filters())

        # ── Treeview ──
        tree_frame = ttk.Frame(main, style="TFrame")
        tree_frame.pack(fill="both", expand=True, pady=(0, 8))

        columns = ("id", "data", "vendedor", "pagamento", "valor", "cliente", "status", "obs")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                  selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("data", text="📅 Data/Hora")
        self.tree.heading("vendedor", text="👤 Vendedor")
        self.tree.heading("pagamento", text="💳 Pagamento")
        self.tree.heading("valor", text="💰 Valor")
        self.tree.heading("cliente", text="👥 Cliente")
        self.tree.heading("status", text="📊 Status")
        self.tree.heading("obs", text="📝 Obs")
        for col in columns:
            self.tree.heading(col, command=lambda c=col: self._sort_tree_by_column(c))

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("data", width=140, anchor="center")
        self.tree.column("vendedor", width=130)
        self.tree.column("pagamento", width=120)
        self.tree.column("valor", width=110, anchor="e")
        self.tree.column("cliente", width=140)
        self.tree.column("status", width=60, anchor="center")
        self.tree.column("obs", width=150)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.configure(xscrollcommand=h_scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        self.tree.bind("<Double-1>", self._on_double_click)

        # Tag para linhas alternadas
        self.tree.tag_configure("odd", background=Colors.TREE_ROW_ODD)
        self.tree.tag_configure("even", background=Colors.TREE_ROW_EVEN)
        self.tree.tag_configure("reversed", background="#3b1c1c")

        # ── Rodapé ──
        footer = ttk.Frame(main, style="TFrame")
        footer.pack(fill="x")

        self.total_label = ttk.Label(footer, text="💰 R$ 0,00 | 🧾 0 vendas",
                                      style="Subtitle.TLabel")
        self.total_label.pack(side="left")

        # Paginação
        nav_frame = ttk.Frame(footer, style="TFrame")
        nav_frame.pack(side="right")

        self.btn_prev = ttk.Button(nav_frame, text="◀ Anterior", style="Filter.TButton",
                                    command=self._prev_page)
        self.btn_prev.pack(side="left", padx=(0, 4))

        self.page_label = ttk.Label(nav_frame, text="Página 1", style="TLabel")
        self.page_label.pack(side="left", padx=(0, 4))

        self.btn_next = ttk.Button(nav_frame, text="Próximo ▶", style="Filter.TButton",
                                    command=self._next_page)
        self.btn_next.pack(side="left")
        self._update_period_button_styles()

    def _get_date_range(self):
        """Retorna (date_from, date_to) baseado nos filtros."""
        if self.active_period.get() == "tudo":
            return None, None
        return self.date_from.get_db_date(), self.date_to.get_db_date()

    def _set_period(self, period):
        self.active_period.set(period)
        self._update_period_button_styles()
        
        now = datetime.now()
        end_dt = now
        
        if period == "hoje":
            start_dt = now
        elif period == "semana":
            start_dt = now - timedelta(days=now.weekday())
        elif period == "mes":
            start_dt = datetime(now.year, now.month, 1)
        elif period == "tudo":
            # For "tudo" the date range doesn't matter (returns None, None), but we can just set to current month
            start_dt = datetime(now.year, now.month, 1)
            
        if period != "custom":
            self.date_from.set_date(start_dt)
            self.date_to.set_date(end_dt)
            
        self.current_page = 1
        self._apply_filters()

    def _activate_custom_period(self):
        self.active_period.set("custom")
        self._update_period_button_styles()
        self.current_page = 1
        self._apply_filters()

    def _update_period_button_styles(self):
        active = self.active_period.get()
        for key, btn in self.period_buttons.items():
            btn.configure(style="PeriodActive.TButton" if key == active else "Period.TButton")

    def _clear_filters(self):
        self.active_period.set("hoje")
        self._update_period_button_styles()
        now = datetime.now()
        self.date_from.set_date(now)
        self.date_to.set_date(now)
        self.filter_seller_var.set("Todos")
        self.filter_payment_var.set("Todos")
        self.filter_status_var.set("Todos")
        self.filter_obs_var.set("")
        self.current_page = 1
        self._apply_filters()

    def _get_filter_params(self) -> dict:
        """Monta parâmetros de filtro."""
        date_from, date_to = self._get_date_range()

        seller_id = None
        seller_text = self.filter_seller_var.get()
        if seller_text != "Todos":
            for s in self.sellers:
                if s.display_name() == seller_text:
                    seller_id = s.id
                    break

        payment = None
        pay_text = self.filter_payment_var.get()
        if pay_text != "Todos":
            for pm in PAYMENT_METHODS:
                if pm["label"] == pay_text:
                    payment = pm["key"]
                    break

        status = None
        status_text = self.filter_status_var.get()
        if status_text == "✅ Ativo":
            status = "ativo"
        elif status_text == "🔴 Estornado":
            status = "estornado"

        obs = self.filter_obs_var.get().strip() or None

        return {
            "date_from": date_from,
            "date_to": date_to,
            "seller_id": seller_id,
            "payment_method": payment,
            "status": status,
            "observation": obs,
            "page": self.current_page,
            "per_page": self.per_page
        }

    def _apply_filters(self):
        """Aplica filtros e recarrega dados."""
        params = self._get_filter_params()

        # Limpar tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        sales, total = SaleDAO.list_filtered(**params)
        self.total_records = total

        for i, sale in enumerate(sales):
            tag = "reversed" if sale.status == "estornado" else ("odd" if i % 2 == 0 else "even")
            pm_label = next((pm["label"] for pm in PAYMENT_METHODS
                             if pm["key"] == sale.payment_method), sale.payment_method)
            self.tree.insert("", "end", iid=str(sale.id), values=(
                sale.id,
                format_datetime(sale.created_at),
                f"{sale.seller_emoji} {sale.seller_name}",
                pm_label,
                sale.formatted_amount(),
                sale.customer_name or "-",
                sale.status_emoji(),
                sale.observation[:30] + "…" if len(sale.observation) > 30 else sale.observation
            ), tags=(tag,))

        # Totais do mesmo filtro (sem paginação)
        total_params = {k: v for k, v in params.items() if k not in ("page", "per_page")}
        all_sales, _ = SaleDAO.list_filtered(page=1, per_page=99999, **total_params)
        active_sales = [s for s in all_sales if s.status == "ativo"]
        total_amount = sum(s.amount for s in active_sales)
        total_count = len(active_sales)
        avg_amount = (total_amount / total_count) if total_count else 0
        self.total_label.configure(
            text=f"💰 {format_currency(total_amount)} | 🧾 {total_count} vendas | "
                 f"📊 Ticket médio: {format_currency(avg_amount)}"
        )

        # Paginação
        total_pages = max(1, (total + self.per_page - 1) // self.per_page)
        self.page_label.configure(text=f"Página {self.current_page}/{total_pages}")
        self.btn_prev.state(["!disabled"] if self.current_page > 1 else ["disabled"])
        self.btn_next.state(["!disabled"] if self.current_page < total_pages else ["disabled"])

    def _sort_tree_by_column(self, col):
        rows = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        descending = not self._tree_sort_state.get(col, False)
        self._tree_sort_state[col] = descending

        if col == "id":
            rows.sort(
                key=lambda item: int(item[0]) if str(item[0]).isdigit() else 0,
                reverse=descending
            )
        elif col == "valor":
            rows.sort(
                key=lambda item: parse_currency(str(item[0]).replace("R$", "").strip()),
                reverse=descending
            )
        else:
            rows.sort(key=lambda item: str(item[0]).lower(), reverse=descending)

        for index, (_, item_id) in enumerate(rows):
            self.tree.move(item_id, "", index)

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._apply_filters()

    def _next_page(self):
        total_pages = max(1, (self.total_records + self.per_page - 1) // self.per_page)
        if self.current_page < total_pages:
            self.current_page += 1
            self._apply_filters()

    def _on_double_click(self, event):
        """Abre detalhe da venda em modal."""
        selection = self.tree.selection()
        if not selection:
            return
        sale_id = int(selection[0])
        self._open_sale_detail(sale_id)

    def _open_sale_detail(self, sale_id: int):
        """Modal de detalhe/edição de venda."""
        sale = SaleDAO.get_by_id(sale_id)
        if not sale:
            return

        modal = tk.Toplevel(self.winfo_toplevel())
        modal.title(f"🧾 Venda #{sale_id}")
        modal.geometry("520x620")
        modal.configure(bg=Colors.BG_MAIN)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        modal.resizable(False, False)

        modal.update_idletasks()
        x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 240
        y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 260
        modal.geometry(f"+{x}+{y}")

        frame = ttk.Frame(modal, style="TFrame")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(frame, text=f"🧾 Venda #{sale_id}", style="Title.TLabel").pack(anchor="w", pady=(0, 16))

        # Info
        info_items = [
            ("📅 Data", format_datetime(sale.created_at)),
            ("💰 Valor", sale.formatted_amount()),
            ("👤 Vendedor", f"{sale.seller_emoji} {sale.seller_name}"),
            ("💳 Pagamento", next((pm["label"] for pm in PAYMENT_METHODS
                                    if pm["key"] == sale.payment_method), sale.payment_method)),
            ("👥 Cliente", sale.customer_name or "-"),
            ("🆔 CPF", sale.customer_cpf or "-"),
            ("📱 Telefone", sale.customer_phone or "-"),
            ("📝 Observação", sale.observation or "-"),
            ("📊 Status", f"{sale.status_emoji()} {sale.status.capitalize()}"),
        ]

        for label, value in info_items:
            row = ttk.Frame(frame, style="TFrame")
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=label, style="Muted.TLabel", width=16).pack(side="left")
            ttk.Label(row, text=value, style="TLabel").pack(side="left")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=16)

        # Edição rápida do valor
        edit_frame = ttk.Frame(frame, style="TFrame")
        edit_frame.pack(fill="x", pady=(0, 8))
        ttk.Label(edit_frame, text="✏️ Editar valor:", style="TLabel").pack(side="left", padx=(0, 8))
        edit_val = tk.StringVar(value=f"{sale.amount:.2f}".replace(".", ","))
        edit_entry = ttk.Entry(edit_frame, textvariable=edit_val, width=15, font=Fonts.BODY)
        edit_entry.pack(side="left", padx=(0, 8))

        # Edição da observação
        obs_frame = ttk.Frame(frame, style="TFrame")
        obs_frame.pack(fill="x", pady=(0, 16))
        ttk.Label(obs_frame, text="📝 Observação:", style="TLabel").pack(side="left", padx=(0, 8))
        edit_obs = tk.StringVar(value=sale.observation)
        ttk.Entry(obs_frame, textvariable=edit_obs, width=30, font=Fonts.BODY).pack(side="left")

        status_lbl = ttk.Label(frame, text="", style="StatusOK.TLabel")
        status_lbl.configure(background=Colors.BG_MAIN)
        status_lbl.pack(anchor="w", pady=(0, 8))

        def save_edit():
            new_amount = parse_currency(edit_val.get())
            if new_amount <= 0:
                status_lbl.configure(text="❌ Valor inválido", style="StatusError.TLabel")
                return
            sale.amount = new_amount
            sale.observation = edit_obs.get().strip()
            SaleDAO.update(sale)
            status_lbl.configure(text="✅ Venda atualizada!", style="StatusOK.TLabel")
            self._apply_filters()

        def reverse():
            if messagebox.askyesno("Estorno", f"Deseja estornar a venda #{sale_id}?",
                                    parent=modal):
                if not self.app._check_settings_password():
                    return
                SaleDAO.reverse(sale_id)
                self.app.set_status(f"🔴 Venda #{sale_id} estornada", "ok")
                self._apply_filters()
                modal.destroy()

        def copy_data():
            data = f"Venda #{sale_id}\n"
            for label, value in info_items:
                data += f"{label}: {value}\n"
            modal.clipboard_clear()
            modal.clipboard_append(data)
            status_lbl.configure(text="📋 Dados copiados!", style="StatusOK.TLabel")

        def print_sale():
            self._print_receipt(sale)

        btn_frame = ttk.Frame(frame, style="TFrame")
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="✅ Salvar", style="Success.TButton",
                   command=save_edit).pack(side="left", padx=(0, 5), fill="x", expand=True)

        if sale.status == "ativo":
            ttk.Button(btn_frame, text="🔴 Estornar", style="Danger.TButton",
                       command=reverse).pack(side="left", padx=(0, 5), fill="x", expand=True)

        ttk.Button(btn_frame, text="📋 Copiar", style="Accent.TButton",
                   command=copy_data).pack(side="left", padx=(0, 5), fill="x", expand=True)
                   
        ttk.Button(btn_frame, text="🖨️ Imprimir", style="Accent.TButton",
                   command=print_sale).pack(side="left", padx=(0, 5), fill="x", expand=True)

        ttk.Button(btn_frame, text="❌ Fechar", style="Filter.TButton",
                   command=modal.destroy).pack(side="left", fill="x", expand=True)

        modal.bind("<Escape>", lambda e: modal.destroy())

    def _print_receipt(self, sale: Sale):
        pm_label = next((pm["label"] for pm in PAYMENT_METHODS if pm["key"] == sale.payment_method), sale.payment_method)
        html_content = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <title>Recibo #{sale.id:06d}</title>
            <style>
                body {{
                    font-family: 'Courier New', Courier, monospace;
                    width: 300px;
                    margin: 0 auto;
                    padding: 20px;
                    color: black;
                }}
                .text-center {{ text-align: center; }}
                .text-right {{ text-align: right; }}
                .bold {{ font-weight: bold; }}
                .divider {{ border-bottom: 1px dashed black; margin: 10px 0; }}
                .row {{ display: flex; justify-content: space-between; }}
                .title {{ font-size: 1.2em; }}
                .total {{ font-size: 1.3em; }}
                @media print {{
                    body {{ width: 100%; margin: 0; padding: 0; }}
                }}
            </style>
        </head>
        <body onload="window.print()">
            <div class="text-center bold title">LUCAS ACRÍLICOS</div>
            <div class="text-center">RECIBO DE VENDA</div>
            <br>
            <div>Data: {format_datetime(sale.created_at)}</div>
            <div>Pedido: #{sale.id:06d}</div>
            <div>Vendedor: {sale.seller_name}</div>
            <div class="divider"></div>
            """
            
        if sale.customer_name:
            html_content += f"<div>Cliente: {sale.customer_name}</div>"
        if sale.customer_cpf:
            html_content += f"<div>CPF: {sale.customer_cpf}</div>"
        if sale.customer_phone:
            html_content += f"<div>Tel: {sale.customer_phone}</div>"
            
        if sale.customer_name or sale.customer_cpf or sale.customer_phone:
            html_content += '<div class="divider"></div>'
            
        html_content += f"""
            <div class="row total bold">
                <span>TOTAL:</span>
                <span>{sale.formatted_amount()}</span>
            </div>
            <br>
            <div>Pagamento: {pm_label}</div>
            """
            
        if sale.observation:
            html_content += f"<div>Obs: {sale.observation}</div>"
            
        html_content += """
            <div class="divider"></div>
        </body>
        </html>
        """

        try:
            fd, path = tempfile.mkstemp(suffix=".html")
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(html_content)
            webbrowser.open('file://' + path)
            self.app.set_status("🖨️ Recibo aberto para impressão", "ok")
        except Exception as e:
            self.app.set_status(f"✕ Erro ao imprimir: {e}", "error")

    def _export_excel(self):
        """Exporta vendas filtradas para Excel (em thread)."""
        self.app.set_status("⏳ Gerando Excel...", "ok")

        def do_export():
            try:
                import openpyxl
                from openpyxl.styles import Font, Alignment, PatternFill

                params = self._get_filter_params()
                params["page"] = 1
                params["per_page"] = 99999
                sales, _ = SaleDAO.list_filtered(**params)

                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Vendas"

                # Header
                headers = ["#", "Data/Hora", "Vendedor", "Pagamento", "Valor", "Cliente", "CPF", "Telefone", "Status", "Observação"]
                header_fill = PatternFill(start_color="7c3aed", end_color="7c3aed", fill_type="solid")
                header_font = Font(bold=True, color="FFFFFF", size=11)

                for col, h in enumerate(headers, 1):
                    cell = ws.cell(row=1, column=col, value=h)
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center")

                for i, sale in enumerate(sales, 2):
                    pm_label = next((pm["label"] for pm in PAYMENT_METHODS
                                     if pm["key"] == sale.payment_method), sale.payment_method)
                    ws.cell(row=i, column=1, value=sale.id)
                    ws.cell(row=i, column=2, value=format_datetime(sale.created_at))
                    ws.cell(row=i, column=3, value=f"{sale.seller_emoji} {sale.seller_name}")
                    ws.cell(row=i, column=4, value=pm_label)
                    ws.cell(row=i, column=5, value=sale.amount)
                    ws.cell(row=i, column=5).number_format = '#,##0.00'
                    ws.cell(row=i, column=6, value=sale.customer_name)
                    ws.cell(row=i, column=7, value=sale.customer_cpf)
                    ws.cell(row=i, column=8, value=sale.customer_phone)
                    ws.cell(row=i, column=9, value=sale.status)
                    ws.cell(row=i, column=10, value=sale.observation)

                # Auto-width
                for col in ws.columns:
                    max_len = max(len(str(cell.value or "")) for cell in col)
                    ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

                import os
                from database import DB_DIR
                filename = f"vendas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                filepath = os.path.join(DB_DIR, filename)
                wb.save(filepath)

                self.after(0, lambda: self.app.set_status(
                    f"✅ Excel exportado: {filename}", "ok"))
            except ImportError:
                self.after(0, lambda: self.app.set_status(
                    "❌ Instale openpyxl: pip install openpyxl", "error"))
            except Exception as e:
                self.after(0, lambda: self.app.set_status(
                    f"❌ Erro na exportação: {str(e)}", "error"))

        threading.Thread(target=do_export, daemon=True).start()

    def on_show(self):
        """Chamado quando a tela é exibida."""
        self.sellers = SellerDAO.get_all(include_inactive=True)
        self.filter_seller_combo["values"] = ["Todos"] + [s.display_name() for s in self.sellers]
        self._apply_filters()
