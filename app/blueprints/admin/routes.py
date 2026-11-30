from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from app.decorators import admin_required
from app.models import (
    User,
    Category,
    Product,
    Order,
    VALID_USER_ROLES,
    VALID_ORDER_STATUSES,
)

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/painel")
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_sellers = User.query.filter_by(role="vendedor").count()
    total_buyers = User.query.filter_by(role="comprador").count()
    total_products = Product.query.count()
    total_orders = Order.query.count()

    paid_orders = Order.query.filter(Order.status != "Cancelado").all()
    gross_merchandise_value = sum(
        (Decimal(str(o.total_amount)) for o in paid_orders),
        Decimal("0.00"),
    ).quantize(Decimal("0.01"))

    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(8).all()
    categories = Category.query.order_by(Category.name.asc()).all()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_sellers=total_sellers,
        total_buyers=total_buyers,
        total_products=total_products,
        total_orders=total_orders,
        gmv=gross_merchandise_value,
        recent_orders=recent_orders,
        categories=categories,
    )


@admin_bp.route("/usuarios")
@login_required
@admin_required
def manage_users():
    role_filter = request.args.get("role", "").strip()
    query = User.query
    if role_filter in VALID_USER_ROLES:
        query = query.filter_by(role=role_filter)

    users = query.order_by(User.created_at.desc()).all()
    return render_template(
        "admin/users.html",
        users=users,
        role_filter=role_filter,
        valid_roles=VALID_USER_ROLES,
    )


@admin_bp.route("/usuario/<int:user_id>/alterar-status", methods=["POST"])
@login_required
@admin_required
def toggle_user_status(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        flash("Usuário não encontrado.", "danger")
        return redirect(url_for("admin.manage_users"))

    if user.id == current_user.id:
        flash("Você não pode desativar sua própria conta de administrador.", "warning")
        return redirect(url_for("admin.manage_users"))

    user.is_active_account = not user.is_active_account
    db.session.commit()
    status_label = "ativada" if user.is_active_account else "desativada"
    flash(f"A conta de '{user.name}' foi {status_label}.", "info")
    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/usuario/<int:user_id>/alterar-perfil", methods=["POST"])
@login_required
@admin_required
def change_user_role(user_id: int):
    user = db.session.get(User, user_id)
    new_role = request.form.get("role", "").strip().lower()

    if user and new_role in VALID_USER_ROLES:
        user.role = new_role
        db.session.commit()
        flash(f"Perfil de '{user.name}' alterado para '{new_role}'.", "success")
    else:
        flash("Não foi possível alterar o perfil do usuário.", "danger")

    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/produtos")
@login_required
@admin_required
def manage_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    categories = Category.query.order_by(Category.name.asc()).all()
    return render_template("admin/products.html", products=products, categories=categories)


@admin_bp.route("/produto/<int:product_id>/moderar", methods=["POST"])
@login_required
@admin_required
def toggle_product_visibility(product_id: int):
    product = db.session.get(Product, product_id)
    if product:
        product.is_active = not product.is_active
        db.session.commit()
        state = "visível no catálogo" if product.is_active else "ocultado pela moderação"
        flash(f"O produto '{product.name}' agora está {state}.", "info")
    return redirect(url_for("admin.manage_products"))


@admin_bp.route("/categoria/nova", methods=["POST"])
@login_required
@admin_required
def create_category():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("Informe o nome da categoria.", "warning")
        return redirect(url_for("admin.manage_products"))

    if Category.query.filter_by(name=name).first():
        flash(f"A categoria '{name}' já existe.", "warning")
        return redirect(url_for("admin.manage_products"))

    category = Category(name=name, description=description)
    db.session.add(category)
    db.session.commit()
    flash(f"Categoria '{name}' criada com sucesso!", "success")
    return redirect(url_for("admin.manage_products"))


@admin_bp.route("/pedidos")
@login_required
@admin_required
def manage_orders():
    orders = Order.query.order_by(Order.order_date.desc()).all()
    return render_template(
        "admin/orders.html",
        orders=orders,
        valid_statuses=VALID_ORDER_STATUSES,
    )


@admin_bp.route("/pedido/<int:order_id>/status", methods=["POST"])
@login_required
@admin_required
def admin_update_order_status(order_id: int):
    order = db.session.get(Order, order_id)
    new_status = request.form.get("status", "").strip()

    if order and new_status in VALID_ORDER_STATUSES:
        order.status = new_status
        for payment in order.payments:
            if new_status == "Pago":
                payment.transaction_status = "Aprovado"
            elif new_status == "Cancelado":
                payment.transaction_status = "Estornado"

        db.session.commit()
        flash(f"Pedido #{order.id} atualizado para '{new_status}'.", "success")
    else:
        flash("Status inválido.", "danger")

    return redirect(url_for("admin.manage_orders"))