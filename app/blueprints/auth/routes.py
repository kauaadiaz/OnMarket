from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        role = request.form.get("role", "comprador").strip().lower()
        lgpd_consent = request.form.get("lgpd_consent") == "on"

        if not lgpd_consent:
            flash(
                "Para criar sua conta, é necessário aceitar o Termo de Privacidade e Proteção de Dados (LGPD).",
                "danger",
            )
            return render_template("auth/register.html")

        if password != confirm_password:
            flash("As senhas informadas não coincidem.", "danger")
            return render_template("auth/register.html")

        if role not in ("comprador", "vendedor"):
            role = "comprador"

        if User.query.filter_by(email=email).first():
            flash("Este endereço de e-mail já está cadastrado na plataforma.", "warning")
            return redirect(url_for("auth.login"))

        try:
            new_user = User(
                name=name,
                email=email,
                phone=phone,
                address=address,
                role=role,
                lgpd_consent=True,
                lgpd_consent_at=datetime.now(timezone.utc),
            )
            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

            flash(
                f"Bem-vindo(a), {new_user.name}! Seu cadastro como {new_user.role.capitalize()} foi concluído com sucesso.",
                "success",
            )
            login_user(new_user)

            if new_user.is_seller():
                return redirect(url_for("seller.dashboard"))
            return redirect(url_for("main.index"))

        except ValueError as err:
            db.session.rollback()
            flash(str(err), "danger")
        except Exception:
            db.session.rollback()
            flash("Ocorreu um erro ao processar seu cadastro. Verifique os dados informados.", "danger")

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("E-mail ou senha inválidos. Tente novamente.", "danger")
            return render_template("auth/login.html")

        if not user.is_active:
            flash("Sua conta encontra-se desativada. Contate o administrador da plataforma.", "danger")
            return render_template("auth/login.html")

        login_user(user, remember=remember)
        flash(f"Olá, {user.name}! Que bom ter você de volta.", "success")

        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)

        if user.is_admin():
            return redirect(url_for("admin.dashboard"))
        if user.is_seller():
            return redirect(url_for("seller.dashboard"))
        return redirect(url_for("main.index"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Você saiu da sua conta com segurança.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/meu-perfil", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        try:
            current_user.name = request.form.get("name", current_user.name).strip()
            current_user.phone = request.form.get("phone", current_user.phone).strip()
            current_user.address = request.form.get("address", current_user.address).strip()

            new_password = request.form.get("new_password", "").strip()
            if new_password:
                current_user.set_password(new_password)

            db.session.commit()
            flash("Seus dados cadastrais foram atualizados com sucesso!", "success")
        except ValueError as err:
            db.session.rollback()
            flash(str(err), "danger")

        return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html")