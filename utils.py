"""
Utilitários: formatação, validação, normalização.
"""
import re
import unicodedata
from datetime import datetime


def normalize_name(name: str) -> str:
    """Remove acentos, lowercase, trim para comparação de duplicidade."""
    name = name.strip()
    nfkd = unicodedata.normalize('NFKD', name)
    without_accents = ''.join(c for c in nfkd if not unicodedata.combining(c))
    return without_accents.lower().strip()


def format_currency(value: float) -> str:
    """Formata valor como R$ 1.234,56."""
    if value is None:
        return "R$ 0,00"
    formatted = f"{value:,.2f}"
    formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def parse_currency(text: str) -> float:
    """Converte texto 'R$ 1.234,56' ou '1234,56' ou '1234.56' para float."""
    text = text.strip()
    text = text.replace("R$", "").strip()
    text = text.replace(" ", "")
    # Se contém vírgula e ponto, remove ponto (separador de milhar) e converte vírgula
    if "," in text and "." in text:
        text = text.replace(".", "")
        text = text.replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        return round(float(text), 2)
    except (ValueError, TypeError):
        return 0.0


def format_datetime(dt) -> str:
    """Formata datetime como DD/MM/YYYY HH:MM."""
    if dt is None:
        return ""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt)
        except (ValueError, TypeError):
            return dt
    return dt.strftime("%d/%m/%Y %H:%M")


def format_date(dt) -> str:
    """Formata datetime como DD/MM/YYYY."""
    if dt is None:
        return ""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt)
        except (ValueError, TypeError):
            return dt
    return dt.strftime("%d/%m/%Y")


def validate_currency_input(char: str) -> bool:
    """Valida se caractere é válido para campo de valor."""
    return char in "0123456789,."


def today_str() -> str:
    """Data de hoje como DD/MM/YYYY."""
    return datetime.now().strftime("%d/%m/%Y")
