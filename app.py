import os
from functools import wraps
from datetime import date
import pymysql
from pymysql.cursors import DictCursorimport os
from urllib.parse import urlparse, unquote
from functools import wraps
from datetime import date
import pymysql
from pymysql.cursors import DictCursor
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-before-deploy")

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

def db():
    # EthioDeploy MySQL addon provides DATABASE_URL automatically.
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
            connect_timeout=10
        )

    # Local/manual fallback for environments without DATABASE_URL.
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "food_dept"),
        charset="utf8mb4", cursorclass=DictCursor, autocommit=True,
        connect_timeout=10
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
    return {"nav": NAV, "current_user": session.get("user"), "current_role": session.get("role")}

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("user") else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        # Учётные записи приложения задаются через переменные окружения.
        expected_user = os.getenv("APP_USERNAME", "admin")
        expected_pass = os.getenv("APP_PASSWORD", "")
        if expected_pass and username == expected_user and password == expected_pass:
            session["user"] = username
            session["role"] = os.getenv("APP_ROLE", "admin_user")
            return redirect(url_for("dashboard"))
        flash("Неверный логин или пароль. Проверьте настройки APP_USERNAME и APP_PASSWORD.", "error")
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

@app.route("/<section>/delete/<int:row_id>", methods=["POST"])
@login_required
@roles_required("admin_user","manager_user")
def delete_row(section, row_id):
    cfg = TABLES.get(section)
    if not cfg: abort(404)
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute(f"DELETE FROM `{cfg['table']}` WHERE `{cfg['pk']}`=%s", (row_id,))
        flash("Запись удалена.", "success")
    except Exception as e:
        flash(f"Не удалось удалить запись: {e}", "error")
    return redirect(url_for("listing", section=section))

@app.route("/reports", methods=["GET","POST"])
@login_required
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

from flask import Flask, render_template, request, redirect, url_for, session, flash, abort

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-before-deploy")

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

def db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "food_dept"),
        charset="utf8mb4", cursorclass=DictCursor, autocommit=True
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
    return {"nav": NAV, "current_user": session.get("user"), "current_role": session.get("role")}

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("user") else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        # Учётные записи приложения задаются через переменные окружения.
        expected_user = os.getenv("APP_USERNAME", "admin")
        expected_pass = os.getenv("APP_PASSWORD", "")
        if expected_pass and username == expected_user and password == expected_pass:
            session["user"] = username
            session["role"] = os.getenv("APP_ROLE", "admin_user")
            return redirect(url_for("dashboard"))
        flash("Неверный логин или пароль. Проверьте настройки APP_USERNAME и APP_PASSWORD.", "error")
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

@app.route("/<section>/delete/<int:row_id>", methods=["POST"])
@login_required
@roles_required("admin_user","manager_user")
def delete_row(section, row_id):
    cfg = TABLES.get(section)
    if not cfg: abort(404)
    try:
        with db() as conn, conn.cursor() as cur:
            cur.execute(f"DELETE FROM `{cfg['table']}` WHERE `{cfg['pk']}`=%s", (row_id,))
        flash("Запись удалена.", "success")
    except Exception as e:
        flash(f"Не удалось удалить запись: {e}", "error")
    return redirect(url_for("listing", section=section))

@app.route("/reports", methods=["GET","POST"])
@login_required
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
