"""
Tela de Configurações: Gerenciamento de Vendedores.
CRUD completo com Treeview, busca, ativar/desativar, edição inline.
"""
import tkinter as tk
from tkinter import ttk, messagebox

from dao import SellerDAO
from models import Seller
from styles import Colors, Fonts


class SettingsScreen(ttk.Frame):
    """Tela de configurações e gerenciamento de vendedores."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.selected_seller_id = None
        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Header ──
        header = ttk.Frame(main, style="TFrame")
        header.pack(fill="x", pady=(0, 16))
        ttk.Label(header, text="⚙️ Configurações — Vendedores", style="Title.TLabel").pack(side="left")

        # ── Content: List (left) + Form (right) ──
        content = ttk.Frame(main, style="TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        # ═══ Parte A: Lista de vendedores ═══
        list_frame = ttk.Frame(content, style="TFrame")
        list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Toolbar
        toolbar = ttk.Frame(list_frame, style="TFrame")
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Button(toolbar, text="➕ Novo", style="Success.TButton",
                   command=self._new_seller).pack(side="left", padx=(0, 4))
        ttk.Button(toolbar, text="✏️ Editar", style="Accent.TButton",
                   command=self._edit_seller).pack(side="left", padx=(0, 4))
        ttk.Button(toolbar, text="🚫 Ativar/Desativar", style="Danger.TButton",
                   command=self._toggle_active).pack(side="left", padx=(0, 4))

        # Search + show inactive
        search_frame = ttk.Frame(list_frame, style="TFrame")
        search_frame.pack(fill="x", pady=(0, 8))

        ttk.Label(search_frame, text="🔎", style="TLabel").pack(side="left", padx=(0, 4))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var,
                                       font=Fonts.BODY)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        self.search_var.trace_add("write", lambda *_: self._refresh_list())

        self.show_inactive = tk.BooleanVar(value=False)
        ttk.Checkbutton(search_frame, text="Mostrar inativos",
                         variable=self.show_inactive,
                         command=self._refresh_list).pack(side="right")

        # Treeview
        tree_frame = ttk.Frame(list_frame, style="TFrame")
        tree_frame.pack(fill="both", expand=True)

        columns = ("emoji", "nome", "atalho", "ativo", "favorito")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                  selectmode="browse")

        self.tree.heading("emoji", text="🙂")
        self.tree.heading("nome", text="👤 Nome")
        self.tree.heading("atalho", text="🔢 Atalho")
        self.tree.heading("ativo", text="✅ Ativo")
        self.tree.heading("favorito", text="⭐ Favorito")

        self.tree.column("emoji", width=50, anchor="center")
        self.tree.column("nome", width=200)
        self.tree.column("atalho", width=70, anchor="center")
        self.tree.column("ativo", width=70, anchor="center")
        self.tree.column("favorito", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._edit_seller())

        self.tree.tag_configure("odd", background=Colors.TREE_ROW_ODD)
        self.tree.tag_configure("even", background=Colors.TREE_ROW_EVEN)
        self.tree.tag_configure("inactive", background="#2d1f1f", foreground=Colors.TEXT_MUTED)

        # ═══ Parte B: Formulário de edição ═══
        form_outer = ttk.LabelFrame(content, text="📝 Detalhes do Vendedor",
                                     style="Card.TLabelframe")
        form_outer.grid(row=0, column=1, sticky="nsew")

        self.form_frame = ttk.Frame(form_outer, style="Card.TFrame")
        self.form_frame.pack(fill="both", expand=True, padx=16, pady=16)

        # Nome
        ttk.Label(self.form_frame, text="👤 Nome *",
                  style="Card.TLabel", font=Fonts.BODY_BOLD).pack(anchor="w")
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(self.form_frame, textvariable=self.name_var,
                                     font=Fonts.BODY)
        self.name_entry.pack(fill="x", ipady=6, pady=(4, 12))

        # Emoji
        ttk.Label(self.form_frame, text="🙂 Emoji",
                  style="Card.TLabel", font=Fonts.BODY_BOLD).pack(anchor="w")
        self.emoji_var = tk.StringVar(value="🙂")
        emoji_entry = ttk.Entry(self.form_frame, textvariable=self.emoji_var,
                                 font=Fonts.BODY, width=5)
        emoji_entry.pack(anchor="w", ipady=4, pady=(4, 12))

        # Atalho
        ttk.Label(self.form_frame, text="🔢 Atalho (1-9)",
                  style="Card.TLabel", font=Fonts.BODY_BOLD).pack(anchor="w")
        self.shortcut_var = tk.StringVar()
        self.shortcut_combo = ttk.Combobox(
            self.form_frame, textvariable=self.shortcut_var,
            values=[""] + [str(i) for i in range(1, 10)],
            state="readonly", width=5, font=Fonts.BODY
        )
        self.shortcut_combo.pack(anchor="w", ipady=4, pady=(4, 12))

        # Checkboxes
        checks = ttk.Frame(self.form_frame, style="Card.TFrame")
        checks.pack(fill="x", pady=(0, 12))

        self.favorite_var = tk.BooleanVar()
        ttk.Checkbutton(checks, text="⭐ Favorito",
                         variable=self.favorite_var,
                         style="Card.TCheckbutton").pack(side="left", padx=(0, 16))

        self.active_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(checks, text="✅ Ativo",
                         variable=self.active_var,
                         style="Card.TCheckbutton").pack(side="left")

        # Status/feedback
        self.form_status = ttk.Label(self.form_frame, text="", style="StatusOK.TLabel")
        self.form_status.configure(background=Colors.BG_CARD)
        self.form_status.pack(anchor="w", pady=(0, 12))

        # Botões
        btns = ttk.Frame(self.form_frame, style="Card.TFrame")
        btns.pack(fill="x")

        ttk.Button(btns, text="✅ Salvar", style="Success.TButton",
                   command=self._save_seller).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ttk.Button(btns, text="❌ Cancelar", style="Danger.TButton",
                   command=self._cancel_edit).pack(side="left", fill="x", expand=True, padx=(5, 0))

        # ── Info ──
        info = ttk.Frame(self.form_frame, style="Card.TFrame")
        info.pack(fill="x", pady=(16, 0))
        ttk.Label(info,
                  text="💡 Dica: Use atalhos Ctrl+1..9 para selecionar\nvendedores rapidamente na tela de venda.",
                  style="Card.TLabel", font=Fonts.SMALL,
                  foreground=Colors.TEXT_MUTED).pack(anchor="w")

        self._clear_form()

    def _refresh_list(self):
        """Recarrega a lista de vendedores."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = self.search_var.get().strip()
        if query:
            sellers = SellerDAO.search(query, include_inactive=self.show_inactive.get())
        else:
            sellers = SellerDAO.get_all(include_inactive=self.show_inactive.get())

        for i, s in enumerate(sellers):
            tag = "inactive" if not s.is_active else ("odd" if i % 2 == 0 else "even")
            self.tree.insert("", "end", iid=str(s.id), values=(
                s.emoji,
                s.name,
                s.shortcut_label(),
                "✅" if s.is_active else "❌",
                "⭐" if s.is_favorite else "-"
            ), tags=(tag,))

    def _on_select(self, event):
        """Ao selecionar vendedor na lista."""
        selection = self.tree.selection()
        if not selection:
            return
        seller_id = int(selection[0])
        self.selected_seller_id = seller_id
        seller = SellerDAO.get_by_id(seller_id)
        if seller:
            self._populate_form(seller)

    def _populate_form(self, seller: Seller):
        """Preenche o formulário com os dados do vendedor."""
        self.name_var.set(seller.name)
        self.emoji_var.set(seller.emoji or "🙂")
        self.shortcut_var.set(str(seller.shortcut) if seller.shortcut else "")
        self.favorite_var.set(seller.is_favorite)
        self.active_var.set(seller.is_active)
        self.form_status.configure(text="")

    def _clear_form(self):
        """Limpa o formulário."""
        self.selected_seller_id = None
        self.name_var.set("")
        self.emoji_var.set("🙂")
        self.shortcut_var.set("")
        self.favorite_var.set(False)
        self.active_var.set(True)
        self.form_status.configure(text="")

    def _new_seller(self):
        """Prepara formulário para novo vendedor."""
        self.tree.selection_remove(self.tree.selection())
        self._clear_form()
        self.name_entry.focus_set()

    def _edit_seller(self):
        """Edita vendedor selecionado."""
        if not self.selected_seller_id:
            self.app.set_status("⚠️ Selecione um vendedor para editar.", "error")
            return
        self.name_entry.focus_set()

    def _save_seller(self):
        """Salva vendedor (novo ou edição)."""
        name = self.name_var.get().strip()
        if not name:
            self.form_status.configure(text="❌ Nome é obrigatório", style="StatusError.TLabel")
            self.name_entry.focus_set()
            return

        shortcut = int(self.shortcut_var.get()) if self.shortcut_var.get() else None

        seller = Seller(
            id=self.selected_seller_id,
            name=name,
            emoji=self.emoji_var.get().strip() or "🙂",
            shortcut=shortcut,
            is_favorite=self.favorite_var.get(),
            is_active=self.active_var.get()
        )

        try:
            if self.selected_seller_id:
                SellerDAO.update(seller)
                self.form_status.configure(text=f"✅ '{name}' atualizado!", style="StatusOK.TLabel")
                self.app.set_status(f"✅ Vendedor '{name}' atualizado", "ok")
            else:
                new_id = SellerDAO.create(seller)
                self.selected_seller_id = new_id
                self.form_status.configure(text=f"✅ '{name}' criado!", style="StatusOK.TLabel")
                self.app.set_status(f"✅ Vendedor '{name}' criado", "ok")

            self._refresh_list()

            # Selecionar o vendedor na tree
            if self.selected_seller_id:
                try:
                    self.tree.selection_set(str(self.selected_seller_id))
                    self.tree.see(str(self.selected_seller_id))
                except Exception:
                    pass

        except ValueError as e:
            self.form_status.configure(text=f"❌ {str(e)}", style="StatusError.TLabel")

    def _cancel_edit(self):
        """Cancela edição."""
        self._clear_form()
        self.tree.selection_remove(self.tree.selection())

    def _toggle_active(self):
        """Ativa/desativa vendedor selecionado."""
        if not self.selected_seller_id:
            self.app.set_status("⚠️ Selecione um vendedor.", "error")
            return

        seller = SellerDAO.get_by_id(self.selected_seller_id)
        if not seller:
            return

        new_status = not seller.is_active
        action = "ativar" if new_status else "desativar"

        if not new_status:
            if not messagebox.askyesno(
                "Confirmar",
                f"Deseja desativar '{seller.name}'?\n\n"
                "O vendedor não aparecerá mais no lançamento de vendas,\n"
                "mas o histórico será preservado.",
                parent=self.winfo_toplevel()
            ):
                return

        SellerDAO.toggle_active(self.selected_seller_id, new_status)
        emoji = "✅" if new_status else "🚫"
        self.app.set_status(f"{emoji} Vendedor '{seller.name}' {'ativado' if new_status else 'desativado'}", "ok")
        self._refresh_list()

        # Atualizar formulário
        updated = SellerDAO.get_by_id(self.selected_seller_id)
        if updated:
            self._populate_form(updated)

    def on_show(self):
        """Chamado quando a tela é exibida."""
        self._refresh_list()
