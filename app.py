from flask import Flask, render_template, request, redirect, url_for, flash
import os
import secrets
import sqlite3
from pathlib import Path
from datetime import date

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

# В Docker база хранится в /data/database.db (постоянный volume).
# При обычном локальном запуске — рядом с app.py.
DATABASE = Path(os.environ.get(
    "DATABASE_PATH",
    str(Path(__file__).with_name("database.db"))
))
DATABASE.parent.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    """Открывает соединение с SQLite и позволяет обращаться к столбцам по имени."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Создаёт таблицу оборудования при первом запуске."""
    connection = get_db_connection()
    connection.execute("BEGIN IMMEDIATE")
    existing = connection.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'equipment'").fetchone()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            manufacturer TEXT NOT NULL,
            inventory_number TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL,
            date_added TEXT NOT NULL
        )
    """)

    # Демонстрационные записи только при создании таблицы.
    if existing is None:
        demo_equipment = [
            ("Рабочая станция", "Компьютер", "Dell", "PC-001", "Исправен", "2026-11-20"),
            ("VivoBook 15", "Ноутбук", "ASUS", "NB-002", "Исправен", "2026-11-21"),
            ("ThinkVision", "Монитор", "Lenovo", "MON-003", "На ремонте", "2026-11-22"),
            ("LaserJet Pro", "Принтер", "HP", "PR-004", "Исправен", "2026-11-23"),
            ("Optical Mouse", "Мышь", "Logitech", "MS-005", "Списан", "2026-11-24"),
        ]
        connection.executemany("""
            INSERT INTO equipment
            (name, category, manufacturer, inventory_number, status, date_added)
            VALUES (?, ?, ?, ?, ?, ?)
        """, demo_equipment)

    connection.commit()
    connection.close()


@app.route("/")
def index():
    """Главная страница со статистикой."""
    connection = get_db_connection()

    total = connection.execute(
        "SELECT COUNT(*) FROM equipment"
    ).fetchone()[0]

    working = connection.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = ?",
        ("Исправен",)
    ).fetchone()[0]

    repair = connection.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = ?",
        ("На ремонте",)
    ).fetchone()[0]

    written_off = connection.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = ?",
        ("Списан",)
    ).fetchone()[0]

    categories = connection.execute("""
        SELECT category, COUNT(*) AS amount
        FROM equipment
        GROUP BY category
        ORDER BY amount DESC
    """).fetchall()

    recent = connection.execute("""
        SELECT * FROM equipment
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    connection.close()

    return render_template(
        "index.html",
        total=total,
        working=working,
        repair=repair,
        written_off=written_off,
        categories=categories,
        recent=recent
    )


@app.route("/equipment")
def equipment():
    """Показывает все записи оборудования."""
    connection = get_db_connection()
    rows = connection.execute(
        "SELECT * FROM equipment ORDER BY id DESC"
    ).fetchall()
    # Преобразуем sqlite3.Row в обычные словари для передачи в JavaScript.
    items = [dict(row) for row in rows]
    connection.close()
    return render_template("equipment.html", items=items)


@app.route("/equipment/add", methods=["POST"])
def add_equipment():
    """Добавляет новую запись из формы."""
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    manufacturer = request.form.get("manufacturer", "").strip()
    inventory_number = request.form.get("inventory_number", "").strip()
    status = request.form.get("status", "").strip()

    if not all([name, category, manufacturer, inventory_number, status]):
        flash("Заполните все поля формы.", "error")
        return redirect(url_for("equipment"))

    if category not in {"Компьютер", "Ноутбук", "Монитор", "Клавиатура", "Мышь", "Принтер", "Другое"} or status not in {"Исправен", "На ремонте", "Списан"}:
        flash("Недопустимая категория или статус.", "error")
        return redirect(url_for("equipment"))

    connection = get_db_connection()
    try:
        connection.execute("""
            INSERT INTO equipment
            (name, category, manufacturer, inventory_number, status, date_added)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, category, manufacturer, inventory_number, status, date.today().isoformat()))
        connection.commit()
        flash("Оборудование успешно добавлено.", "success")
    except sqlite3.IntegrityError:
        flash("Такой инвентарный номер уже существует.", "error")
    finally:
        connection.close()

    return redirect(url_for("equipment"))


@app.route("/equipment/update/<int:item_id>", methods=["POST"])
def update_equipment(item_id):
    """Изменяет данные существующей записи."""
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    manufacturer = request.form.get("manufacturer", "").strip()
    inventory_number = request.form.get("inventory_number", "").strip()
    status = request.form.get("status", "").strip()

    if not all([name, category, manufacturer, inventory_number, status]):
        flash("Заполните все поля формы.", "error")
        return redirect(url_for("equipment"))

    if category not in {"Компьютер", "Ноутбук", "Монитор", "Клавиатура", "Мышь", "Принтер", "Другое"} or status not in {"Исправен", "На ремонте", "Списан"}:
        flash("Недопустимая категория или статус.", "error")
        return redirect(url_for("equipment"))

    connection = get_db_connection()
    try:
        cursor = connection.execute("""
            UPDATE equipment
            SET name = ?, category = ?, manufacturer = ?,
                inventory_number = ?, status = ?
            WHERE id = ?
        """, (name, category, manufacturer, inventory_number, status, item_id))
        connection.commit()
        flash("Данные оборудования обновлены." if cursor.rowcount else "Запись не найдена.", "success" if cursor.rowcount else "error")
    except sqlite3.IntegrityError:
        flash("Такой инвентарный номер уже используется.", "error")
    finally:
        connection.close()

    return redirect(url_for("equipment"))


@app.route("/equipment/delete/<int:item_id>", methods=["POST"])
def delete_equipment(item_id):
    """Удаляет запись по её ID."""
    connection = get_db_connection()
    cursor = connection.execute("DELETE FROM equipment WHERE id = ?", (item_id,))
    connection.commit()
    connection.close()
    flash("Запись удалена." if cursor.rowcount else "Запись не найдена.", "success" if cursor.rowcount else "error")
    return redirect(url_for("equipment"))


@app.route("/management")
def management():
    """Страница с технической информацией о системе."""
    connection = get_db_connection()
    total = connection.execute(
        "SELECT COUNT(*) FROM equipment"
    ).fetchone()[0]
    connection.close()

    return render_template(
        "management.html",
        total=total,
        database_name=DATABASE.name
    )


# Инициализация выполняется при импорте приложения, чтобы база создавалась
# и при запуске через Gunicorn внутри Docker.
init_db()


if __name__ == "__main__":
    # Для локальной разработки. В Docker используется Gunicorn.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
