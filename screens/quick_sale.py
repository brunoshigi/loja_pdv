"""
Tela de Lançamento Rápido — Interface Premium.
"""
import tkinter as tk
from tkinter import ttk
from models import PAYMENT_METHODS
from dao import SellerDAO, SaleDAO
from models import Sale
from utils import parse_currency, format_currency, format_datetime
from styles import Colors, Fonts
import os
import tempfile
import webbrowser
from datetime import datetime


class QuickSaleScreen(ttk.Frame):
    """Tela principal de lançamento de vendas."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.sellers = []
        self.shortcut_map = {}
        self.selected_payment = tk.StringVar(value="")
        self.selected_seller_id = tk.IntVar(value=0)
        self.observation_var = tk.StringVar()
        self.customer_name_var = tk.StringVar()
        self.customer_cpf_var = tk.StringVar()
        self.customer_phone_var = tk.StringVar()
        self._payment_buttons = {}
        self.requirements_label = None
        self.save_button = None
        self._build_ui()
        self._bind_shortcuts()
        self.reload_sellers()

    def _build_ui(self):
        # Scrollable container
        canvas = tk.Canvas(self, bg=Colors.BG_MAIN, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        main = ttk.Frame(canvas, style="TFrame")
        cw = canvas.create_window((0, 0), window=main, anchor="nw")

        main.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                     lambda e: (canvas.configure(scrollregion=canvas.bbox("all")),
                                canvas.itemconfig(cw, width=e.width)))

        def _mousewheel(e):
            canvas.yview_scroll(-1 * (e.delta // 120), "units")
        canvas.bind_all("<MouseWheel>", _mousewheel, add="+")

        content = ttk.Frame(main, style="TFrame")
        content.pack(fill="both", expand=True, padx=24, pady=14)

        # ── Header ──
        header = ttk.Frame(content, style="TFrame")
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(header, text="Nova Venda", style="Title.TLabel").pack(side="left")

        # Hora atual
        ttk.Label(header,
                  text=f"📅 {datetime.now().strftime('%d/%m/%Y  %H:%M')}",
                  style="Muted.TLabel").pack(side="right")

        # ═══ 2 Colunas ═══
        cols = ttk.Frame(content, style="TFrame")
        cols.pack(fill="both", expand=True, pady=(0, 8))
        cols.columnconfigure(0, weight=3)
        cols.columnconfigure(1, weight=2)

        # ── COLUNA ESQUERDA ──
        left_card = tk.Frame(cols, bg=Colors.BG_CARD, highlightthickness=0)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # Gold top bar on card
        tk.Frame(left_card, bg=Colors.BRAND_GOLD, height=2).pack(fill="x")

        left = tk.Frame(left_card, bg=Colors.BG_CARD)
        left.pack(fill="both", expand=True, padx=16, pady=14)

        # Section label
        tk.Label(left, text="DADOS DA VENDA", bg=Colors.BG_CARD,
                 fg=Colors.BRAND_GOLD, font=(Fonts.FAMILY, 9, "bold")).pack(anchor="w", pady=(0, 10))

        # Valor
        tk.Label(left, text="Valor *", bg=Colors.BG_CARD,
                 fg=Colors.TEXT_SECONDARY, font=Fonts.BODY_BOLD).pack(anchor="w")

        self.value_entry = tk.Entry(
            left, font=Fonts.VALUE_INPUT, bg=Colors.BG_INPUT,
            fg=Colors.SUCCESS, insertbackground=Colors.SUCCESS,
            relief="flat", justify="center", bd=0,
            highlightthickness=2, highlightcolor=Colors.ACCENT,
            highlightbackground=Colors.BORDER
        )
        self.value_entry.pack(fill="x", ipady=8, pady=(4, 12))
        self.value_entry.insert(0, "0,00")
        self.value_entry.bind("<FocusIn>", self._on_value_focus)
        self.value_entry.bind("<KeyRelease>", self._format_value_live)

        # Vendedor
        tk.Label(left, text="Vendedor *", bg=Colors.BG_CARD,
                 fg=Colors.TEXT_SECONDARY, font=Fonts.BODY_BOLD).pack(anchor="w")

        self.seller_combo = ttk.Combobox(left, state="readonly", font=Fonts.BODY, height=8)
        self.seller_combo.pack(fill="x", ipady=4, pady=(4, 4))
        self.seller_combo.bind("<Button-1>", lambda e: self.after(10, lambda: self.seller_combo.event_generate("<Down>")))
        self.seller_combo.bind("<<ComboboxSelected>>", self._on_seller_selected)

        self.seller_shortcuts_frame = tk.Frame(left, bg=Colors.BG_CARD)
        self.seller_shortcuts_frame.pack(fill="x", pady=(0, 10))

        # Pagamento
        tk.Label(left, text="Forma de Pagamento *", bg=Colors.BG_CARD,
                 fg=Colors.TEXT_SECONDARY, font=Fonts.BODY_BOLD).pack(anchor="w", pady=(0, 6))

        pay_frame = tk.Frame(left, bg=Colors.BG_CARD)
        pay_frame.pack(fill="x", pady=(0, 12))

        style_map = {"dinheiro": "Cash", "pix": "Pix", "debito": "Debit",
                     "credito": "Credit", "boleto": "Boleto"}

        for pm in PAYMENT_METHODS:
            sn = style_map.get(pm["key"], "Cash")
            btn = ttk.Button(pay_frame, text=pm["label"],
                             style=f"{sn}.TButton",
                             command=lambda k=pm["key"], s=sn: self._select_payment(k, s))
            btn.pack(side="left", padx=(0, 4), fill="x", expand=True)
            self._payment_buttons[pm["key"]] = (btn, sn)

        # Observação
        tk.Label(left, text="Observação", bg=Colors.BG_CARD,
                 fg=Colors.TEXT_MUTED, font=Fonts.SMALL).pack(anchor="w")
        self.obs_entry = ttk.Entry(left, textvariable=self.observation_var, font=Fonts.BODY)
        self.obs_entry.pack(fill="x", ipady=3, pady=(2, 0))

        # ── COLUNA DIREITA: Cliente ──
        right_card = tk.Frame(cols, bg=Colors.BG_CARD, highlightthickness=0)
        right_card.grid(row=0, column=1, sticky="nsew")

        tk.Frame(right_card, bg=Colors.ACCENT, height=2).pack(fill="x")

        right = tk.Frame(right_card, bg=Colors.BG_CARD)
        right.pack(fill="both", expand=True, padx=16, pady=14)

        tk.Label(right, text="DADOS DO CLIENTE", bg=Colors.BG_CARD,
                 fg=Colors.ACCENT_LIGHT, font=(Fonts.FAMILY, 9, "bold")).pack(anchor="w", pady=(0, 10))

        tk.Label(right, text="opcional — vincule a venda a um cliente",
                 bg=Colors.BG_CARD, fg=Colors.TEXT_MUTED,
                 font=(Fonts.FAMILY, 9)).pack(anchor="w", pady=(0, 12))

        for label_text, var, entry_attr, fmt_fn in [
            ("Nome do Cliente", self.customer_name_var, "customer_name_entry", None),
            ("CPF", self.customer_cpf_var, "customer_cpf_entry", self._format_cpf_live),
            ("Telefone", self.customer_phone_var, "customer_phone_entry", self._format_phone_live),
        ]:
            tk.Label(right, text=label_text, bg=Colors.BG_CARD,
                     fg=Colors.TEXT_SECONDARY, font=Fonts.BODY_BOLD).pack(anchor="w")
            entry = ttk.Entry(right, textvariable=var, font=Fonts.BODY)
            entry.pack(fill="x", ipady=5, pady=(3, 12))
            setattr(self, entry_attr, entry)
            if fmt_fn:
                entry.bind("<KeyRelease>", fmt_fn)

        # ═══ Botão de Ação ═══
        action_frame = ttk.Frame(content, style="TFrame")
        action_frame.pack(fill="x", pady=(6, 4))

        self.save_button = ttk.Button(
            action_frame, text="✅  Salvar e Nova Venda   (Enter)",
            style="Success.TButton", command=self._save_and_new
        )
        self.save_button.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.save_button.state(["disabled"])

        ttk.Button(
            action_frame, text="Limpar   (Esc)",
            style="Filter.TButton", command=self._clear_form
        ).pack(side="right")

        self.requirements_label = ttk.Label(content, text="", style="Muted.TLabel")
        self.requirements_label.pack(anchor="w", pady=(0, 4))

        # Shortcuts bar
        shortcuts_bar = tk.Frame(content, bg=Colors.BG_CARD)
        shortcuts_bar.pack(fill="x", pady=(6, 0))
        tk.Label(shortcuts_bar,
                 text="  ⌨️  Ctrl+1..9 Vendedor   •   Alt+1..5 Pagamento   •   Enter Salvar   •   Esc Limpar  ",
                 bg=Colors.BG_CARD, fg=Colors.TEXT_MUTED,
                 font=(Fonts.FAMILY, 9), pady=5).pack()
        self._update_form_state()

    # ─────────────────────────────────────────────
    #  Shortcuts
    # ─────────────────────────────────────────────
    def _bind_shortcuts(self):
        top = self.winfo_toplevel()
        top.bind("<Return>", self._on_enter)
        top.bind("<Control-Return>", lambda e: self._save_and_new())
        top.bind("<Escape>", lambda e: self._clear_form())
        top.bind("<Control-l>", lambda e: self.seller_combo.focus_set())

        style_map = {"dinheiro": "Cash", "pix": "Pix", "debito": "Debit",
                     "credito": "Credit", "boleto": "Boleto"}
        for pm in PAYMENT_METHODS:
            top.bind(f"<Alt-Key-{pm['shortcut']}>",
                     lambda e, k=pm["key"], s=style_map[pm["key"]]: self._select_payment(k, s))

    def _on_enter(self, event):
        if self.winfo_toplevel().focus_get() == self.seller_combo:
            return
        self._save_and_new()

    def _on_value_focus(self, event):
        self.value_entry.select_range(0, tk.END)

    def _format_value_live(self, event):
        if event.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab", "Return",
                            "Control_L", "Control_R", "Alt_L", "Alt_R", "Shift_L", "Shift_R"):
            return
        text = self.value_entry.get()
        cleaned, has_comma = "", False
        for c in text:
            if c.isdigit():
                cleaned += c
            elif c in (",", ".") and not has_comma:
                cleaned += ","
                has_comma = True
        if cleaned != text:
            pos = self.value_entry.index(tk.INSERT)
            self.value_entry.delete(0, tk.END)
            self.value_entry.insert(0, cleaned)
            try:
                self.value_entry.icursor(min(pos, len(cleaned)))
            except Exception:
                pass
        self._update_form_state()

    def _format_cpf_live(self, event):
        if event.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab"):
            return
        digits = ''.join(c for c in self.customer_cpf_var.get() if c.isdigit())[:11]
        fmt = ""
        for i, d in enumerate(digits):
            if i in (3, 6):
                fmt += "."
            elif i == 9:
                fmt += "-"
            fmt += d
        self.customer_cpf_var.set(fmt)
        self.customer_cpf_entry.icursor(len(fmt))

    def _format_phone_live(self, event):
        if event.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab"):
            return
        digits = ''.join(c for c in self.customer_phone_var.get() if c.isdigit())[:11]
        fmt = ""
        for i, d in enumerate(digits):
            if i == 0:
                fmt += "("
            elif i == 2:
                fmt += ") "
            elif i == 7:
                fmt += "-"
            fmt += d
        self.customer_phone_var.set(fmt)
        self.customer_phone_entry.icursor(len(fmt))

    # ─────────────────────────────────────────────
    #  Seller management
    # ─────────────────────────────────────────────
    def reload_sellers(self):
        self.sellers = SellerDAO.get_all(include_inactive=False)
        self.shortcut_map = SellerDAO.get_shortcut_map()
        self.seller_combo["values"] = [s.display_name() for s in self.sellers]

        for w in self.seller_shortcuts_frame.winfo_children():
            w.destroy()

        if self.shortcut_map:
            for sc in sorted(self.shortcut_map.keys()):
                s = self.shortcut_map[sc]
                tk.Label(
                    self.seller_shortcuts_frame,
                    text=f" Ctrl+{sc} → {s.emoji} {s.name} ",
                    bg=Colors.BG_INPUT, fg=Colors.TEXT_MUTED,
                    font=(Fonts.FAMILY, 8), padx=3, pady=1
                ).pack(side="left", padx=(0, 3))

        for i in range(1, 10):
            self.winfo_toplevel().bind(f"<Control-Key-{i}>", self._seller_shortcut_handler)
        self._update_form_state()

    def _seller_shortcut_handler(self, event):
        try:
            num = int(event.keysym)
        except (ValueError, AttributeError):
            return
        if num in self.shortcut_map:
            seller = self.shortcut_map[num]
            self.selected_seller_id.set(seller.id)
            self.seller_combo.set(seller.display_name())
            self.app.set_status(f"👤 {seller.display_name()}", "ok")
            self._update_form_state()



    def _on_seller_selected(self, event):
        for s in self.sellers:
            if s.display_name() == self.seller_combo.get():
                self.selected_seller_id.set(s.id)
                self._update_form_state()
                return
        self.selected_seller_id.set(0)
        self._update_form_state()

    def _select_payment(self, key, style_name):
        self.selected_payment.set(key)
        for k, (btn, sn) in self._payment_buttons.items():
            btn.configure(style=f"{sn}Active.TButton" if k == key else f"{sn}.TButton")
        label = next((pm["label"] for pm in PAYMENT_METHODS if pm["key"] == key), key)
        self.app.set_status(f"💳 {label}", "ok")
        self._update_form_state()

    def _get_missing_requirements(self):
        missing = []
        if parse_currency(self.value_entry.get().strip()) <= 0:
            missing.append("valor")
        if self.selected_seller_id.get() == 0:
            selected = self.seller_combo.get().strip()
            found = next((s for s in self.sellers if s.display_name() == selected), None)
            if found:
                self.selected_seller_id.set(found.id)
            else:
                missing.append("vendedor")
        if not self.selected_payment.get():
            missing.append("pagamento")
        return missing

    def _update_form_state(self):
        missing = self._get_missing_requirements()
        if missing:
            self.save_button.state(["disabled"])
            if self.requirements_label:
                self.requirements_label.configure(
                    text=f"Campos obrigatórios pendentes: {', '.join(missing)}"
                )
        else:
            self.save_button.state(["!disabled"])
            if self.requirements_label:
                self.requirements_label.configure(text="Pronto para salvar a venda.")

    # ─────────────────────────────────────────────
    #  Save / Clear
    # ─────────────────────────────────────────────
    def _validate(self) -> bool:
        amount = parse_currency(self.value_entry.get().strip())
        if amount <= 0:
            self.value_entry.configure(highlightbackground=Colors.ERROR, highlightcolor=Colors.ERROR)
            self.app.set_status("✕ Valor inválido", "error")
            self.value_entry.focus_set()
            return False
        self.value_entry.configure(highlightbackground=Colors.BORDER, highlightcolor=Colors.ACCENT)

        if self.selected_seller_id.get() == 0:
            for s in self.sellers:
                if s.display_name() == self.seller_combo.get().strip():
                    self.selected_seller_id.set(s.id)
                    break
            if self.selected_seller_id.get() == 0:
                self.app.set_status("✕ Selecione um vendedor", "error")
                self.seller_combo.focus_set()
                return False

        if not self.selected_payment.get():
            self.app.set_status("✕ Selecione a forma de pagamento", "error")
            return False
        return True

    def _save_and_new(self):
        self._update_form_state()
        if not self._validate():
            return

        amount = parse_currency(self.value_entry.get())
        sale = Sale(
            amount=amount,
            seller_id=self.selected_seller_id.get(),
            payment_method=self.selected_payment.get(),
            observation=self.observation_var.get().strip(),
            customer_name=self.customer_name_var.get().strip(),
            customer_cpf=self.customer_cpf_var.get().strip(),
            customer_phone=self.customer_phone_var.get().strip()
        )

        try:
            sale_id = SaleDAO.create(sale)
            sale.id = sale_id
            sale.created_at = datetime.now()
            
            seller = SellerDAO.get_by_id(self.selected_seller_id.get())
            if seller:
                sale.seller_name = seller.name
                sale.seller_emoji = seller.emoji
            else:
                sale.seller_name = "Desconhecido"
                sale.seller_emoji = ""

            pm = next((p["label"] for p in PAYMENT_METHODS if p["key"] == sale.payment_method), "")
            client = f"  •  {sale.customer_name}" if sale.customer_name else ""
            self.app.set_status(
                f"✓ Venda #{sale_id}  •  {format_currency(amount)}  •  "
                f"{seller.display_name() if seller else '?'}  •  {pm}{client}", "ok"
            )
            self._show_receipt_modal(sale)
            self._clear_form()
        except Exception as e:
            self.app.set_status(f"✕ Erro: {e}", "error")

    def _show_receipt_modal(self, sale: Sale):
        modal = tk.Toplevel(self.winfo_toplevel())
        modal.title("🖨️ Recibo de Venda")
        modal.geometry("400x550")
        modal.configure(bg=Colors.BG_CARD)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        modal.resizable(False, False)

        x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 200
        y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 275
        modal.geometry(f"+{x}+{y}")

        content = tk.Frame(modal, bg="#ffffff", padx=20, pady=20)
        content.pack(fill="both", expand=True, padx=20, pady=20)

        # Print Preview Layout (Simulating paper)
        tk.Label(content, text="LUCAS ACRÍLICOS", bg="#ffffff", fg="#000000",
                 font=("Courier", 16, "bold")).pack(pady=(0, 5))
        tk.Label(content, text="RECIBO DE VENDA", bg="#ffffff", fg="#000000",
                 font=("Courier", 12)).pack(pady=(0, 15))

        tk.Label(content, text=f"Data: {format_datetime(sale.created_at)}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        tk.Label(content, text=f"Pedido: #{sale.id:06d}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        tk.Label(content, text=f"Vendedor: {sale.seller_name}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        
        tk.Frame(content, bg="#000000", height=1).pack(fill="x", pady=10)

        if sale.customer_name:
            tk.Label(content, text=f"Cliente: {sale.customer_name}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        if sale.customer_cpf:
            tk.Label(content, text=f"CPF: {sale.customer_cpf}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        if sale.customer_phone:
            tk.Label(content, text=f"Tel: {sale.customer_phone}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")

        tk.Frame(content, bg="#000000", height=1).pack(fill="x", pady=10)

        tk.Label(content, text="TOTAL:", bg="#ffffff", fg="#000000", font=("Courier", 12, "bold"), anchor="w").pack(side="left")
        tk.Label(content, text=sale.formatted_amount(), bg="#ffffff", fg="#000000", font=("Courier", 14, "bold"), anchor="e").pack(side="right")
        
        # Reset pack layout for the below components
        bottom_frame = tk.Frame(content, bg="#ffffff")
        bottom_frame.pack(fill="x", pady=(30, 0))

        pm_label = next((pm["label"] for pm in PAYMENT_METHODS if pm["key"] == sale.payment_method), sale.payment_method)
        tk.Label(bottom_frame, text=f"Pagamento: {pm_label}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w").pack(fill="x")
        
        if sale.observation:
            tk.Label(bottom_frame, text=f"Obs: {sale.observation}", bg="#ffffff", fg="#000000", font=("Courier", 10), anchor="w", wraplength=340, justify="left").pack(fill="x", pady=(5,0))

        tk.Frame(content, bg="#000000", height=1).pack(fill="x", pady=10)

        # Action Buttons Container
        action_frame = tk.Frame(modal, bg=Colors.BG_CARD)
        action_frame.pack(fill="x", pady=10, padx=20)

        ttk.Button(action_frame, text="🖨️ Imprimir", style="Success.TButton",
                   command=lambda: self._print_receipt(sale)).pack(side="left", fill="x", expand=True, padx=(0, 5))
                   
        ttk.Button(action_frame, text="Nova Venda (Esc)", style="Filter.TButton",
                   command=lambda: modal.destroy()).pack(side="right", fill="x", expand=True)

        modal.bind("<Return>", lambda e: self._print_receipt(sale))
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
                    width: 300px; /* Largura padrão de bobina térmica */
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

    def _clear_form(self):
        self.value_entry.delete(0, tk.END)
        self.value_entry.insert(0, "0,00")
        self.value_entry.configure(highlightbackground=Colors.BORDER, highlightcolor=Colors.ACCENT)
        self.seller_combo.set("")
        self.selected_seller_id.set(0)
        self.selected_payment.set("")
        self.observation_var.set("")
        self.customer_name_var.set("")
        self.customer_cpf_var.set("")
        self.customer_phone_var.set("")
        for k, (btn, sn) in self._payment_buttons.items():
            btn.configure(style=f"{sn}.TButton")
        self._update_form_state()
        self.value_entry.focus_set()
        self.value_entry.select_range(0, tk.END)

    def on_show(self):
        self.reload_sellers()
        self.value_entry.focus_set()
        self.value_entry.select_range(0, tk.END)
