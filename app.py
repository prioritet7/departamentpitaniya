import os
from urllib.parse import urlparse, unquote
from functools import wraps
from datetime import date
import pymysql
from pymysql.cursors import DictCursor
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or "local-development-only-change-me"

TABLES = {
    "beneficiaries": {"title": "Получатели", "table": "beneficiary", "pk": "id_beneficiary",
        "columns": [("full_name","ФИО","text"),("birth_date","Дата рождения","date"),("phone","Телефон","text"),("address","Адрес","text"),("status","Статус","text"),("id_category","Категория (ID)","number")]},
    "applications": {"title": "Заявки", "table": "application", "pk": "id_application",
        "columns": [("application_date","Дата","date"),("status","Статус","text"),("comment","Комментарий","text"),("id_beneficiary","Получатель (ID)","number"),("id_employee","Сотрудник (ID)","number")]},
    "points": {"title": "Пункты питания", "table": "point", "pk": "id_point",
        "columns": [("name","Название","text"),("point_type","Тип","text"),("address","Адрес","text"),("phone","Телефон","text"),("capacity","Вместимость","number")]},
    "employees": {"title": "Сотрудники", "table": "employee", "pk": "id_employee",
        "columns": [("full_name","ФИО","text"),("position","Должность","text"),("phone","Телефон","text"),("id_point","Пункт питания (ID)","number")]},
    "categories": {"title": "Категории", "table": "category", "pk": "id_category",
        "columns": [("name","Название","text"),("description","Описание","text"),("discount_percent","Скидка, %","number")]},
    "products": {"title": "Продукты", "table": "product", "pk": "id_product",
        "columns": [("name","Название","text"),("unit","Ед. изм.","text"),("calories","Калорийность","number")]},
    "suppliers": {"title": "Поставщики", "table": "supplier", "pk": "id_supplier",
        "columns": [("name","Название","text"),("inn","ИНН","text"),("phone","Телефон","text"),("address","Адрес","text")]},
    "deliveries": {"title": "Поставки", "table": "delivery", "pk": "id_delivery",
        "columns": [("delivery_date","Дата поставки","date"),("id_supplier","Поставщик (ID)","number"),("id_point","Пункт питания (ID)","number")]},
    "delivery-items": {"title": "Состав поставок", "table": "delivery_item", "pk": "id_delivery_item",
        "columns": [("quantity","Количество","number"),("price","Цена","number"),("id_delivery","Поставка (ID)","number"),("id_product","Продукт (ID)","number")]},
    "issues": {"title": "Выдача питания", "table": "issue", "pk": "id_issue",
        "columns": [("issue_date","Дата","date"),("issue_type","Вид выдачи","text"),("id_beneficiary","Получатель (ID)","number"),("id_point","Пункт питания (ID)","number"),("id_employee","Сотрудник (ID)","number")]},
    "issue-items": {"title": "Состав выдач", "table": "issue_item", "pk": "id_issue_item",
        "columns": [("quantity","Количество","number"),("id_issue","Выдача (ID)","number"),("id_product","Продукт (ID)","number")]},
    "stock": {"title": "Остатки", "table": "stock", "pk": "id_stock",
        "columns": [("quantity","Количество","number"),("id_point","Пункт питания (ID)","number"),("id_product","Продукт (ID)","number")]},
}

NAV = [
    ("dashboard","Главная"), ("beneficiaries","Получатели"), ("applications","Заявки"),
    ("issues","Выдача питания"), ("points","Пункты питания"), ("employees","Сотрудники"),
    ("deliveries","Поставки"), ("stock","Остатки"), ("products","Продукты"),
    ("categories","Категории"), ("suppliers","Поставщики"), ("reports","Отчёты")
]

USER_ROLES = {
    "admin_user": "Администратор",
    "manager_user": "Менеджер",
    "employee_user": "Сотрудник",
}

# Права приложения соответствуют разделу 3.2 отчёта:
# employee_user = operator_user из отчёта.
ROLE_VIEW = {
    "employee_user": {"beneficiaries", "categories", "points", "products", "stock", "issues", "issue-items"},
    "manager_user": set(TABLES.keys()),
    "admin_user": set(TABLES.keys()),
}
ROLE_ADD = {
    "employee_user": {"issues", "issue-items"},
    "manager_user": {"beneficiaries", "categories", "applications", "points", "employees", "products", "suppliers", "deliveries", "delivery-items"},
    "admin_user": set(TABLES.keys()),
}
ROLE_DELETE = {
    "employee_user": set(),
    "manager_user": set(),
    "admin_user": set(TABLES.keys()),
}

def ensure_users_table():
    """Create the application accounts table and bootstrap the first admin once."""
    with db() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS app_users (
                id_user INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(30) NOT NULL,
                is_active TINYINT(1) NOT NULL DEFAULT 1,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        cur.execute("SELECT COUNT(*) AS n FROM app_users")
        count = cur.fetchone()["n"]
        if count == 0:
            bootstrap_username = os.getenv("APP_USERNAME", "admin").strip()
            bootstrap_password = os.getenv("APP_PASSWORD", "")
            if bootstrap_username and bootstrap_password:
                cur.execute(
                    "INSERT INTO app_users (username, password_hash, role, is_active) VALUES (%s,%s,%s,1)",
                    (bootstrap_username, generate_password_hash(bootstrap_password), "admin_user"),
                )


def db():
    """Connect using EthioDeploy DATABASE_URL, with local settings as fallback."""
    database_url = os.getenv("DATABASE_URL", "").strip()
    if database_url:
        parsed = urlparse(database_url)
        if not parsed.hostname or not parsed.path.strip("/"):
            raise RuntimeError("DATABASE_URL has an invalid format.")
        return pymysql.connect(
            host=parsed.hostname,
            port=parsed.port or 3306,
            user=unquote(parsed.username or ""),
            password=unquote(parsed.password or ""),
            database=unquote(parsed.path.lstrip("/")),
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=True,
            connect_timeout=10,
        )

    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "food_dept"),
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
        connect_timeout=10,
    )

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def roles_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get("user"):
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return deco

@app.context_processor
def common():
    role = session.get("role")
    return {
        "nav": NAV, "current_user": session.get("user"), "current_role": role,
        "role_labels": USER_ROLES, "allowed_sections": ROLE_VIEW.get(role, set()),
        "can_add": lambda section: section in ROLE_ADD.get(role, set()),
        "can_delete": lambda section: section in ROLE_DELETE.get(role, set()),
    }

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("user") else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            ensure_users_table()
            with db() as conn, conn.cursor() as cur:
                cur.execute(
                    "SELECT id_user, username, password_hash, role, is_active FROM app_users WHERE username=%s",
                    (username,),
                )
                user = cur.fetchone()
            if user and user["is_active"] and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id_user"]
                session["user"] = user["username"]
                session["role"] = user["role"]
                return redirect(url_for("dashboard"))
            flash("Неверный логин или пароль, либо учётная запись отключена.", "error")
        except Exception as e:
            flash(f"Не удалось выполнить вход: {e}", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    stats = {}
    error = None
    try:
        with db() as conn, conn.cursor() as cur:
            for key, sql in {
                "beneficiaries":"SELECT COUNT(*) n FROM beneficiary",
                "applications":"SELECT COUNT(*) n FROM application WHERE status='на рассмотрении'",
                "issues":"SELECT COUNT(*) n FROM issue WHERE issue_date=CURDATE()",
                "products":"SELECT COUNT(*) n FROM product"
            }.items():
                cur.execute(sql); stats[key] = cur.fetchone()["n"]
    except Exception as e:
        error = str(e)
    return render_template("dashboard.html", stats=stats, db_error=error)

@app.route("/<section>")
@login_required
def listing(section):
    if section == "reports":
        return redirect(url_for("reports"))
    cfg = TABLES.get(section)
    if not cfg: abort(404)
    if section not in ROLE_VIEW.get(session.get("role"), set()):
        abort(403)
    rows, error = [], None
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute(f"SELECT * FROM `{cfg['table']}` ORDER BY `{cfg['pk']}` DESC LIMIT 300")
            rows = cur.fetchall()
    except Exception as e:
        error = str(e)
    return render_template("table.html", cfg=cfg, rows=rows, section=section, error=error)

@app.route("/<section>/add", methods=["POST"])
@login_required
def add_row(section):
    cfg = TABLES.get(section)
    if not cfg: abort(404)
    if section not in ROLE_ADD.get(session.get("role"), set()):
        abort(403)
    fields = cfg["columns"]
    values = [request.form.get(name) or None for name,_,_ in fields]
    names = [name for name,_,_ in fields]
    try:
        with db() as conn, conn.cursor() as cur:
            cols = ", ".join(f"`{n}`" for n in names)
            marks = ", ".join(["%s"] * len(names))
            cur.execute(f"INSERT INTO `{cfg['table']}` ({cols}) VALUES ({marks})", values)
        flash("Запись добавлена.", "success")
    except Exception as e:
        flash(f"Не удалось добавить запись: {e}", "error")
    return redirect(url_for("listing", section=section))

@app.route("/beneficiaries/archive/<int:row_id>", methods=["POST"])
@login_required
@roles_required("admin_user", "manager_user")
def archive_beneficiary(row_id):
    """Archive or restore a beneficiary without deleting linked history."""
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status FROM beneficiary WHERE id_beneficiary=%s",
                (row_id,),
            )
            beneficiary = cur.fetchone()
            if not beneficiary:
                flash("Получатель не найден.", "error")
            else:
                current_status = (beneficiary.get("status") or "").strip().lower()
                if current_status == "неактивен":
                    new_status = "Активен"
                    message = "Получатель восстановлен."
                else:
                    new_status = "Неактивен"
                    message = "Получатель перемещён в архив. История заявок и выдач сохранена."
                cur.execute(
                    "UPDATE beneficiary SET status=%s WHERE id_beneficiary=%s",
                    (new_status, row_id),
                )
                flash(message, "success")
    except Exception as e:
        flash(f"Не удалось изменить статус получателя: {e}", "error")
    return redirect(url_for("listing", section="beneficiaries"))


@app.route("/<section>/delete/<int:row_id>", methods=["POST"])
@login_required
@roles_required("admin_user")
def delete_row(section, row_id):
    cfg = TABLES.get(section)
    if not cfg:
        abort(404)

    try:
        with db() as conn:
            # Удаляем связанные записи и основную запись одной транзакцией.
            conn.begin()
            try:
                with conn.cursor() as cur:
                    if section == "beneficiaries":
                        # Сначала состав выдач, затем выдачи, заявки и получателя.
                        cur.execute(
                            "DELETE FROM issue_item WHERE id_issue IN "
                            "(SELECT id_issue FROM issue WHERE id_beneficiary=%s)",
                            (row_id,),
                        )
                        cur.execute(
                            "DELETE FROM issue WHERE id_beneficiary=%s",
                            (row_id,),
                        )
                        cur.execute(
                            "DELETE FROM application WHERE id_beneficiary=%s",
                            (row_id,),
                        )

                    cur.execute(
                        f"DELETE FROM `{cfg['table']}` WHERE `{cfg['pk']}`=%s",
                        (row_id,),
                    )
                    deleted = cur.rowcount

                conn.commit()
                if deleted:
                    if section == "beneficiaries":
                        flash(
                            "Получатель и связанные с ним заявки, выдачи и составы выдач удалены.",
                            "success",
                        )
                    else:
                        flash("Запись удалена.", "success")
                else:
                    flash("Запись не найдена.", "error")
            except Exception:
                conn.rollback()
                raise
    except Exception as e:
        flash(f"Не удалось удалить запись: {e}", "error")

    return redirect(url_for("listing", section=section))

@app.route("/users", methods=["GET", "POST"])
@login_required
@roles_required("admin_user")
def users():
    ensure_users_table()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "employee_user")
        if not username or len(username) > 80:
            flash("Укажите логин длиной не более 80 символов.", "error")
        elif len(password) < 8:
            flash("Пароль должен содержать не менее 8 символов.", "error")
        elif role not in USER_ROLES:
            flash("Выбрана неизвестная роль.", "error")
        else:
            try:
                with db() as conn, conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO app_users (username, password_hash, role, is_active) VALUES (%s,%s,%s,1)",
                        (username, generate_password_hash(password), role),
                    )
                flash("Пользователь создан.", "success")
            except pymysql.err.IntegrityError:
                flash("Такой логин уже существует.", "error")
            except Exception as e:
                flash(f"Не удалось создать пользователя: {e}", "error")
        return redirect(url_for("users"))

    with db() as conn, conn.cursor() as cur:
        cur.execute("SELECT id_user, username, role, is_active, created_at FROM app_users ORDER BY id_user")
        rows = cur.fetchall()
    return render_template("users.html", users=rows, roles=USER_ROLES)

@app.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@roles_required("admin_user")
def toggle_user(user_id):
    if user_id == session.get("user_id"):
        flash("Нельзя отключить собственную учётную запись.", "error")
        return redirect(url_for("users"))
    ensure_users_table()
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute("SELECT role, is_active FROM app_users WHERE id_user=%s", (user_id,))
            target = cur.fetchone()
            if not target:
                flash("Пользователь не найден.", "error")
            elif target["role"] == "admin_user" and target["is_active"]:
                cur.execute("SELECT COUNT(*) AS n FROM app_users WHERE role='admin_user' AND is_active=1")
                if cur.fetchone()["n"] <= 1:
                    flash("Нельзя отключить последнего активного администратора.", "error")
                else:
                    cur.execute("UPDATE app_users SET is_active=0 WHERE id_user=%s", (user_id,))
                    flash("Учётная запись отключена.", "success")
            else:
                new_state = 0 if target["is_active"] else 1
                cur.execute("UPDATE app_users SET is_active=%s WHERE id_user=%s", (new_state, user_id))
                flash("Учётная запись включена." if new_state else "Учётная запись отключена.", "success")
    except Exception as e:
        flash(f"Не удалось изменить пользователя: {e}", "error")
    return redirect(url_for("users"))

@app.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@roles_required("admin_user")
def delete_user(user_id):
    if user_id == session.get("user_id"):
        flash("Нельзя удалить собственную учётную запись.", "error")
        return redirect(url_for("users"))
    ensure_users_table()
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute("SELECT role, is_active FROM app_users WHERE id_user=%s", (user_id,))
            target = cur.fetchone()
            if not target:
                flash("Пользователь не найден.", "error")
            elif target["role"] == "admin_user" and target["is_active"]:
                cur.execute("SELECT COUNT(*) AS n FROM app_users WHERE role='admin_user' AND is_active=1")
                if cur.fetchone()["n"] <= 1:
                    flash("Нельзя удалить последнего активного администратора.", "error")
                else:
                    cur.execute("DELETE FROM app_users WHERE id_user=%s", (user_id,))
                    flash("Пользователь удалён.", "success")
            else:
                cur.execute("DELETE FROM app_users WHERE id_user=%s", (user_id,))
                flash("Пользователь удалён.", "success")
    except Exception as e:
        flash(f"Не удалось удалить пользователя: {e}", "error")
    return redirect(url_for("users"))

@app.route("/reports", methods=["GET","POST"])
@login_required
@roles_required("admin_user", "manager_user")
def reports():
    rows, error = [], None
    start = request.form.get("date_from", date.today().replace(day=1).isoformat())
    end = request.form.get("date_to", date.today().isoformat())
    if request.method == "POST":
        try:
            with db() as conn, conn.cursor() as cur:
                cur.callproc("sp_issue_report", (start, end))
                rows = cur.fetchall()
        except Exception as e:
            error = str(e)
    return render_template("reports.html", rows=rows, error=error, date_from=start, date_to=end)

@app.errorhandler(403)
def forbidden(_):
    return render_template("message.html", title="Доступ запрещён", message="У вашей роли нет прав на это действие."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="Страница не найдена", message="Проверьте адрес страницы."), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
