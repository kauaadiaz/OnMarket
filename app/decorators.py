from functools import wraps
from flask import flash, redirect, url_for, abort, request
from flask_login import current_user


def buyer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Por favor, faça login para realizar compras e acessar seu painel.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        if not current_user.is_active:
            flash("Sua conta está temporariamente desativada. Entre em contato com o suporte.", "danger")
            return redirect(url_for("main.index"))
        if current_user.role not in ("comprador", "administrador"):
            flash("Esta área é exclusiva para contas de Consumidor (Comprador).", "warning")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated_function


def seller_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Faça login com sua conta de Vendedor para gerenciar seus produtos.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        if not current_user.is_active:
            flash("Sua conta de vendedor está desativada. Contate a administração.", "danger")
            return redirect(url_for("main.index"))
        if current_user.role not in ("vendedor", "administrador"):
            flash("Acesso restrito! Apenas Vendedores cadastrados podem acessar o painel do lojista.", "danger")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Acesso restrito à administração da plataforma.", "danger")
            return redirect(url_for("auth.login", next=request.url))
        if not current_user.is_active or current_user.role != "administrador":
            abort(403)
        return f(*args, **kwargs)
    return decorated_function