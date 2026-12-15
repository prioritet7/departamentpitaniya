import os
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
