"""
Data Access Objects: operações CRUD para vendedores e vendas.
"""
import json
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from database import get_connection
from models import Seller, Sale, AuditEntry
from utils import normalize_name


# ─────────────────────────────────────────────
#  SellerDAO
# ─────────────────────────────────────────────
class SellerDAO:
    """CRUD completo para vendedores."""

    @staticmethod
    def create(seller: Seller) -> int:
        conn = get_connection()
        try:
            seller.name_key = normalize_name(seller.name)
            # Verificar duplicidade
            existing = conn.execute(
                "SELECT id FROM sellers WHERE name_key = ?",
                (seller.name_key,)
            ).fetchone()
            if existing:
                raise ValueError(f"Vendedor '{seller.name}' já existe.")

            # Verificar atalho único
            if seller.shortcut:
                dup = conn.execute(
                    "SELECT id FROM sellers WHERE shortcut = ? AND is_active = 1",
                    (seller.shortcut,)
                ).fetchone()
                if dup:
                    raise ValueError(f"Atalho {seller.shortcut} já está em uso.")

            cursor = conn.execute(
                """INSERT INTO sellers (name, name_key, emoji, shortcut, is_active, is_favorite)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (seller.name, seller.name_key, seller.emoji or "🙂",
                 seller.shortcut, int(seller.is_active), int(seller.is_favorite))
            )
            conn.commit()
            seller_id = cursor.lastrowid

            # Auditoria
            SellerDAO._audit(conn, seller_id, "criação",
                             {"nome": seller.name, "emoji": seller.emoji, "atalho": seller.shortcut})
            conn.commit()
            return seller_id
        finally:
            conn.close()

    @staticmethod
    def update(seller: Seller) -> None:
        conn = get_connection()
        try:
            seller.name_key = normalize_name(seller.name)

            # Verificar duplicidade (excluir próprio)
            existing = conn.execute(
                "SELECT id FROM sellers WHERE name_key = ? AND id != ?",
                (seller.name_key, seller.id)
            ).fetchone()
            if existing:
                raise ValueError(f"Vendedor '{seller.name}' já existe.")

            # Verificar atalho único (excluir próprio)
            if seller.shortcut:
                dup = conn.execute(
                    "SELECT id FROM sellers WHERE shortcut = ? AND is_active = 1 AND id != ?",
                    (seller.shortcut, seller.id)
                ).fetchone()
                if dup:
                    raise ValueError(f"Atalho {seller.shortcut} já está em uso.")

            conn.execute(
                """UPDATE sellers SET name=?, name_key=?, emoji=?, shortcut=?,
                   is_active=?, is_favorite=?, updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (seller.name, seller.name_key, seller.emoji or "🙂",
                 seller.shortcut, int(seller.is_active), int(seller.is_favorite), seller.id)
            )
            conn.commit()

            SellerDAO._audit(conn, seller.id, "edição",
                             {"nome": seller.name, "emoji": seller.emoji,
                              "atalho": seller.shortcut, "ativo": seller.is_active})
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def toggle_active(seller_id: int, is_active: bool) -> None:
        conn = get_connection()
        try:
            conn.execute(
                """UPDATE sellers SET is_active=?, updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (int(is_active), seller_id)
            )
            conn.commit()
            action = "ativação" if is_active else "desativação"
            SellerDAO._audit(conn, seller_id, action, {"ativo": is_active})
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_all(include_inactive: bool = False) -> List[Seller]:
        conn = get_connection()
        try:
            if include_inactive:
                rows = conn.execute(
                    "SELECT * FROM sellers ORDER BY is_favorite DESC, name"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sellers WHERE is_active = 1 ORDER BY is_favorite DESC, name"
                ).fetchall()
            return [SellerDAO._row_to_seller(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_by_id(seller_id: int) -> Optional[Seller]:
        conn = get_connection()
        try:
            row = conn.execute("SELECT * FROM sellers WHERE id = ?", (seller_id,)).fetchone()
            return SellerDAO._row_to_seller(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def search(query: str, include_inactive: bool = False) -> List[Seller]:
        conn = get_connection()
        try:
            key = normalize_name(query)
            sql = "SELECT * FROM sellers WHERE name_key LIKE ?"
            params = [f"%{key}%"]
            if not include_inactive:
                sql += " AND is_active = 1"
            sql += " ORDER BY is_favorite DESC, name"
            rows = conn.execute(sql, params).fetchall()
            return [SellerDAO._row_to_seller(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_shortcut_map() -> dict:
        """Retorna mapa {shortcut: seller} para vendedores ativos com atalho."""
        sellers = SellerDAO.get_all(include_inactive=False)
        return {s.shortcut: s for s in sellers if s.shortcut}

    @staticmethod
    def get_available_shortcuts() -> List[int]:
        """Retorna lista de atalhos disponíveis (1-9)."""
        conn = get_connection()
        try:
            rows = conn.execute(
                "SELECT shortcut FROM sellers WHERE shortcut IS NOT NULL AND is_active = 1"
            ).fetchall()
            used = {r['shortcut'] for r in rows}
            return [i for i in range(1, 10) if i not in used]
        finally:
            conn.close()

    @staticmethod
    def _row_to_seller(row) -> Seller:
        return Seller(
            id=row['id'],
            name=row['name'],
            name_key=row['name_key'],
            emoji=row['emoji'] or "🙂",
            shortcut=row['shortcut'],
            is_active=bool(row['is_active']),
            is_favorite=bool(row['is_favorite']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )

    @staticmethod
    def _audit(conn, seller_id: int, action: str, details: dict):
        conn.execute(
            "INSERT INTO audit_log (entity, entity_id, action, details) VALUES (?, ?, ?, ?)",
            ("seller", seller_id, action, json.dumps(details, ensure_ascii=False))
        )


# ─────────────────────────────────────────────
#  SaleDAO
# ─────────────────────────────────────────────
class SaleDAO:
    """CRUD para vendas com filtros e paginação."""

    @staticmethod
    def create(sale: Sale) -> int:
        conn = get_connection()
        try:
            cursor = conn.execute(
                """INSERT INTO sales (amount, seller_id, payment_method, observation,
                   customer_name, customer_cpf, customer_phone, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (sale.amount, sale.seller_id, sale.payment_method,
                 sale.observation or "",
                 sale.customer_name or "", sale.customer_cpf or "",
                 sale.customer_phone or "", sale.status or "ativo")
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    @staticmethod
    def update(sale: Sale) -> None:
        conn = get_connection()
        try:
            conn.execute(
                """UPDATE sales SET amount=?, seller_id=?, payment_method=?,
                   observation=?, customer_name=?, customer_cpf=?,
                   customer_phone=?, updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (sale.amount, sale.seller_id, sale.payment_method,
                 sale.observation or "",
                 sale.customer_name or "", sale.customer_cpf or "",
                 sale.customer_phone or "", sale.id)
            )
            conn.commit()
            conn.execute(
                "INSERT INTO audit_log (entity, entity_id, action, details) VALUES (?, ?, ?, ?)",
                ("sale", sale.id, "edição",
                 json.dumps({"valor": sale.amount, "vendedor": sale.seller_id,
                             "pagamento": sale.payment_method}, ensure_ascii=False))
            )
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def reverse(sale_id: int) -> None:
        """Estorna uma venda (soft delete)."""
        conn = get_connection()
        try:
            conn.execute(
                """UPDATE sales SET status='estornado', updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (sale_id,)
            )
            conn.commit()
            conn.execute(
                "INSERT INTO audit_log (entity, entity_id, action, details) VALUES (?, ?, ?, ?)",
                ("sale", sale_id, "estorno", "{}")
            )
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def list_filtered(
        date_from: str = None, date_to: str = None,
        seller_id: int = None, payment_method: str = None,
        status: str = None, observation: str = None,
        page: int = 1, per_page: int = 50
    ) -> Tuple[List[Sale], int]:
        """Lista vendas com filtros e paginação. Retorna (vendas, total)."""
        conn = get_connection()
        try:
            where_clauses = []
            params = []

            if date_from:
                where_clauses.append("s.created_at >= ?")
                params.append(date_from)
            if date_to:
                where_clauses.append("s.created_at <= ?")
                params.append(date_to + " 23:59:59")
            if seller_id:
                where_clauses.append("s.seller_id = ?")
                params.append(seller_id)
            if payment_method:
                where_clauses.append("s.payment_method = ?")
                params.append(payment_method)
            if status:
                where_clauses.append("s.status = ?")
                params.append(status)
            if observation:
                where_clauses.append("s.observation LIKE ?")
                params.append(f"%{observation}%")

            where = " AND ".join(where_clauses) if where_clauses else "1=1"

            # Count
            count_sql = f"SELECT COUNT(*) as total FROM sales s WHERE {where}"
            total = conn.execute(count_sql, params).fetchone()['total']

            # Data
            offset = (page - 1) * per_page
            data_sql = f"""
                SELECT s.*, sl.name as seller_name, sl.emoji as seller_emoji
                FROM sales s
                LEFT JOIN sellers sl ON s.seller_id = sl.id
                WHERE {where}
                ORDER BY s.created_at DESC
                LIMIT ? OFFSET ?
            """
            rows = conn.execute(data_sql, params + [per_page, offset]).fetchall()

            sales = []
            for r in rows:
                sales.append(Sale(
                    id=r['id'], amount=r['amount'], seller_id=r['seller_id'],
                    seller_name=r['seller_name'] or "?",
                    seller_emoji=r['seller_emoji'] or "",
                    payment_method=r['payment_method'],
                    observation=r['observation'] or "",
                    customer_name=r['customer_name'] or "",
                    customer_cpf=r['customer_cpf'] or "",
                    customer_phone=r['customer_phone'] or "",
                    status=r['status'],
                    created_at=r['created_at'], updated_at=r['updated_at']
                ))
            return sales, total
        finally:
            conn.close()

    @staticmethod
    def get_totals(date_from: str = None, date_to: str = None,
                   seller_id: int = None, payment_method: str = None,
                   status: str = "ativo") -> dict:
        """Retorna totais agregados."""
        conn = get_connection()
        try:
            where_clauses = ["s.status = ?"]
            params = [status]

            if date_from:
                where_clauses.append("s.created_at >= ?")
                params.append(date_from)
            if date_to:
                where_clauses.append("s.created_at <= ?")
                params.append(date_to + " 23:59:59")
            if seller_id:
                where_clauses.append("s.seller_id = ?")
                params.append(seller_id)
            if payment_method:
                where_clauses.append("s.payment_method = ?")
                params.append(payment_method)

            where = " AND ".join(where_clauses)

            row = conn.execute(
                f"""SELECT COALESCE(SUM(s.amount), 0) as total,
                           COUNT(*) as count,
                           COALESCE(AVG(s.amount), 0) as avg
                    FROM sales s WHERE {where}""",
                params
            ).fetchone()

            return {
                "total": row['total'],
                "count": row['count'],
                "avg": row['avg']
            }
        finally:
            conn.close()

    @staticmethod
    def get_daily_totals(days: int = 7, date_from: str = None, date_to: str = None) -> List[dict]:
        """Retorna totais por dia (últimos N dias ou por intervalo)."""
        conn = get_connection()
        try:
            where_clauses = ["status = 'ativo'"]
            params = []

            if date_from:
                where_clauses.append("created_at >= ?")
                params.append(date_from)
            if date_to:
                where_clauses.append("created_at <= ?")
                params.append(date_to + " 23:59:59")
            if not date_from and not date_to:
                where_clauses.append("created_at >= datetime('now', 'localtime', ?)")
                params.append(f"-{days} days")

            where = " AND ".join(where_clauses)
            rows = conn.execute(
                f"""SELECT DATE(created_at) as day,
                           SUM(amount) as total,
                           COUNT(*) as count
                    FROM sales
                    WHERE {where}
                    GROUP BY DATE(created_at)
                    ORDER BY day ASC""",
                params
            ).fetchall()
            return [{"day": r['day'], "total": r['total'], "count": r['count']} for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_seller_ranking(date_from: str = None, date_to: str = None, limit: int = 5) -> List[dict]:
        """Ranking de vendedores por valor."""
        conn = get_connection()
        try:
            where_clauses = ["s.status = 'ativo'"]
            params = []
            if date_from:
                where_clauses.append("s.created_at >= ?")
                params.append(date_from)
            if date_to:
                where_clauses.append("s.created_at <= ?")
                params.append(date_to + " 23:59:59")

            where = " AND ".join(where_clauses)
            rows = conn.execute(
                f"""SELECT sl.name, sl.emoji, SUM(s.amount) as total, COUNT(*) as count
                    FROM sales s
                    JOIN sellers sl ON s.seller_id = sl.id
                    WHERE {where}
                    GROUP BY s.seller_id
                    ORDER BY total DESC
                    LIMIT ?""",
                params + [limit]
            ).fetchall()
            return [{"name": r['name'], "emoji": r['emoji'] or "🙂",
                      "total": r['total'], "count": r['count']} for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_payment_breakdown(date_from: str = None, date_to: str = None) -> List[dict]:
        """Breakdown por forma de pagamento."""
        conn = get_connection()
        try:
            where_clauses = ["status = 'ativo'"]
            params = []
            if date_from:
                where_clauses.append("created_at >= ?")
                params.append(date_from)
            if date_to:
                where_clauses.append("created_at <= ?")
                params.append(date_to + " 23:59:59")

            where = " AND ".join(where_clauses)
            rows = conn.execute(
                f"""SELECT payment_method, SUM(amount) as total, COUNT(*) as count
                    FROM sales WHERE {where}
                    GROUP BY payment_method
                    ORDER BY total DESC""",
                params
            ).fetchall()
            return [{"method": r['payment_method'], "total": r['total'],
                      "count": r['count']} for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_by_id(sale_id: int) -> Optional[Sale]:
        conn = get_connection()
        try:
            row = conn.execute(
                """SELECT s.*, sl.name as seller_name, sl.emoji as seller_emoji
                   FROM sales s
                   LEFT JOIN sellers sl ON s.seller_id = sl.id
                   WHERE s.id = ?""",
                (sale_id,)
            ).fetchone()
            if not row:
                return None
            return Sale(
                id=row['id'], amount=row['amount'], seller_id=row['seller_id'],
                seller_name=row['seller_name'] or "?",
                seller_emoji=row['seller_emoji'] or "",
                payment_method=row['payment_method'],
                observation=row['observation'] or "",
                customer_name=row['customer_name'] or "",
                customer_cpf=row['customer_cpf'] or "",
                customer_phone=row['customer_phone'] or "",
                status=row['status'],
                created_at=row['created_at'], updated_at=row['updated_at']
            )
        finally:
            conn.close()
