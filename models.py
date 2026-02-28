"""
Modelos de dados do sistema PDV.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Seller:
    """Representa um vendedor."""
    id: Optional[int] = None
    name: str = ""
    name_key: str = ""
    emoji: str = "🙂"
    shortcut: Optional[int] = None
    is_active: bool = True
    is_favorite: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def display_name(self) -> str:
        """Nome formatado com emoji para exibição."""
        return f"{self.emoji} {self.name}" if self.emoji else self.name

    def shortcut_label(self) -> str:
        """Label do atalho para exibição."""
        return str(self.shortcut) if self.shortcut else "-"


@dataclass
class Sale:
    """Representa uma venda."""
    id: Optional[int] = None
    amount: float = 0.0
    seller_id: Optional[int] = None
    seller_name: str = ""
    seller_emoji: str = ""
    payment_method: str = ""
    observation: str = ""
    customer_name: str = ""
    customer_cpf: str = ""
    customer_phone: str = ""
    status: str = "ativo"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def formatted_amount(self) -> str:
        """Valor formatado em reais."""
        return f"R$ {self.amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def status_emoji(self) -> str:
        return "✅" if self.status == "ativo" else "🔴"


@dataclass
class AuditEntry:
    """Registro de auditoria."""
    id: Optional[int] = None
    entity: str = ""
    entity_id: int = 0
    action: str = ""
    details: str = ""
    created_at: Optional[datetime] = None


# Métodos de pagamento disponíveis
PAYMENT_METHODS = [
    {"key": "dinheiro", "label": "💵 Dinheiro", "emoji": "💵", "shortcut": 1},
    {"key": "pix",      "label": "🟦 PIX",      "emoji": "🟦", "shortcut": 2},
    {"key": "debito",   "label": "💳 Débito",    "emoji": "💳", "shortcut": 3},
    {"key": "credito",  "label": "🧾 Crédito",   "emoji": "🧾", "shortcut": 4},
    {"key": "boleto",   "label": "📄 Boleto",    "emoji": "📄", "shortcut": 5},
]
