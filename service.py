import csv
import io
from database import get_connection


class ExpenseService:
    """Handles database operations, SQL summaries, and automated CSV ingestion."""

    def add_expense(self, title: str, category: str, amount: float) -> dict:
        clean_title = title.strip()
        clean_category = category.strip().title()
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO expenses (title, category, amount) VALUES (?, ?, ?)",
            (clean_title, clean_category, amount),
        )
        conn.commit()
        expense_id = cursor.lastrowid
        conn.close()
        return {
            "id": expense_id,
            "title": clean_title,
            "category": clean_category,
            "amount": amount,
        }

    def get_all_expenses(self, category: str | None = None) -> list[dict]:
        conn = get_connection()
        if category:
            rows = conn.execute(
                "SELECT * FROM expenses WHERE LOWER(category) = LOWER(?) ORDER BY id DESC",
                (category.strip(),),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def delete_expense(self, expense_id: int) -> bool:
        conn = get_connection()
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def get_category_summary(self) -> list[dict]:
        conn = get_connection()
        rows = conn.execute("""
            SELECT category, COUNT(*) AS total_items, ROUND(SUM(amount), 2) AS total_spent
            FROM expenses
            GROUP BY category
            ORDER BY total_spent DESC
        """).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def ingest_csv(self, file_content: str) -> dict:
        """Automates parsing, deduplication, validation, and bulk insertion from CSV."""
        reader = csv.DictReader(io.StringIO(file_content))
        inserted, skipped = 0, 0
        seen = set()

        for row in reader:
            try:
                title = (row.get("title") or "").strip()
                category = (row.get("category") or "").strip().title()
                amount = float(row.get("amount", 0))

                record_key = (title.lower(), category.lower(), amount)
                if not title or not category or amount <= 0 or record_key in seen:
                    skipped += 1
                    continue

                seen.add(record_key)
                self.add_expense(title, category, amount)
                inserted += 1
            except (ValueError, TypeError):
                skipped += 1

        return {"inserted_records": inserted, "skipped_invalid_or_duplicate": skipped}