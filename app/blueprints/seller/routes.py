import os
import uuid
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.decorators import seller_required
from app.models import Product, Category, Order, OrderItem, ensure_default_categories
from app.services.analytics_service import AnalyticsService

seller_bp = Blueprint("seller", __name__)


def _allowed_image(filename: str) -> bool:
    allowed = current_app.config.get("ALLOWED_IMAGE_EXTENSIONS", {"png", "jpg", "jpeg", "webp"})
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def _handle_product_image_upload() -> str | None:
    uploaded_file = request.files.get("image_file")
    if uploaded_file and uploaded_file.filename:
        if not _allowed_image(uploaded_file.filename):
            raise ValueError("Formato de imagem inválido. Utilize PNG, JPG, JPEG ou WEBP.")
        ext = secure_filename(uploaded_file.filename).rsplit(".", 1)[1].lower()
        unique_name = f"prod_{current_user.id}_{uuid.uuid4().hex[:10]}.{ext}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        uploaded_file.save(save_path)
        return url_for("static", filename=f"uploads/{unique_name}")

    image_url = request.form.get("image_url", "").strip()
    return image_url if image_url else None


@seller_bp.route("/painel")
@login_required
@seller_required
def dashboard():
    ensure_default_categories()
    products = (
        Product.query.filter_by(seller_id=current_user.id)
        .order_by(Product.created_at.desc())
        .all()
    )
    metrics = AnalyticsService.get_seller_metrics(current_user.id)
    categories = Category.query.order_by(Category.name.asc()).all()

    return render_template(
        "seller/dashboard.html",
        products=products,
        metrics=metrics,
        categories=categories,
    )


@seller_bp.route("/produto/novo", methods=["GET", "POST"])
@login_required
@seller_required
def create_product():
    ensure_default_categories()
    categories = Category.query.order_by(Category.name.asc()).all()

    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            description = request.form.get("description", "").strip()
            price_raw = request.form.get("price", "0").replace(",", ".")
            stock_quantity = request.form.get("stock_quantity", 0, type=int)
            category_id = request.form.get("category_id", type=int)

            image_path = _handle_product_image_upload()

            new_product = Product(
                name=name,
                description=description,
                price=Decimal(price_raw),
                stock_quantity=stock_quantity,
                category_id=category_id,
                seller_id=current_user.id,
            )
            if image_path:
                new_product.image_url = image_path

            db.session.add(new_product)
            db.session.commit()

            flash(f"Produto '{new_product.name}' cadastrado e publicado no catálogo!", "success")
            return redirect(url_for("seller.dashboard"))

        except (ValueError, Exception) as err:
            db.session.rollback()
            flash(f"Erro ao cadastrar produto: {err}", "danger")

    return render_template(
        "seller/product_form.html",
        product=None,
        categories=categories,
    )


@seller_bp.route("/produto/<int:product_id>/editar", methods=["GET", "POST"])
@login_required
@seller_required
def edit_product(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or (product.seller_id != current_user.id and not current_user.is_admin()):
        flash("Você não tem permissão para editar este produto.", "danger")
        return redirect(url_for("seller.dashboard"))

    categories = Category.query.order_by(Category.name.asc()).all()

    if request.method == "POST":
        try:
            product.name = request.form.get("name", product.name).strip()
            product.description = request.form.get("description", product.description).strip()
            price_raw = request.form.get("price", str(product.price)).replace(",", ".")
            product.price = Decimal(price_raw)
            product.stock_quantity = request.form.get("stock_quantity", product.stock_quantity, type=int)
            product.category_id = request.form.get("category_id", product.category_id, type=int)
            product.is_active = request.form.get("is_active") == "on"

            new_image = _handle_product_image_upload()
            if new_image:
                product.image_url = new_image

            db.session.commit()
            flash(f"Produto '{product.name}' atualizado com sucesso!", "success")
            return redirect(url_for("seller.dashboard"))

        except (ValueError, Exception) as err:
            db.session.rollback()
            flash(f"Erro ao atualizar produto: {err}", "danger")

    return render_template(
        "seller/product_form.html",
        product=product,
        categories=categories,
    )


@seller_bp.route("/produto/<int:product_id>/estoque", methods=["POST"])
@login_required
@seller_required
def update_stock(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or (product.seller_id != current_user.id and not current_user.is_admin()):
        flash("Operação não autorizada.", "danger")
        return redirect(url_for("seller.dashboard"))

    try:
        new_stock = request.form.get("stock_quantity", 0, type=int)
        product.stock_quantity = new_stock
        db.session.commit()
        flash(f"Estoque de '{product.name}' atualizado para {new_stock} unidades.", "success")
    except ValueError as err:
        db.session.rollback()
        flash(str(err), "danger")

    return redirect(url_for("seller.dashboard"))


@seller_bp.route("/pedidos-recebidos")
@login_required
@seller_required
def seller_orders():
    seller_order_items = (
        OrderItem.query.join(Product)
        .join(Order)
        .filter(Product.seller_id == current_user.id)
        .order_by(Order.order_date.desc())
        .all()
    )

    return render_template("seller/seller_orders.html", seller_items=seller_order_items)


@seller_bp.route("/pedido/<int:order_id>/atualizar-status", methods=["POST"])
@login_required
@seller_required
def update_order_shipping_status(order_id: int):
    order = db.session.get(Order, order_id)
    if not order:
        flash("Pedido não encontrado.", "danger")
        return redirect(url_for("seller.seller_orders"))

    belongs_to_seller = any(
        item.product and item.product.seller_id == current_user.id for item in order.items
    )
    if not belongs_to_seller and not current_user.is_admin():
        flash("Você não tem permissão para alterar este pedido.", "danger")
        return redirect(url_for("seller.seller_orders"))

    new_status = request.form.get("status", "").strip()
    if new_status in ("Em separação", "Enviado", "Entregue"):
        order.status = new_status
        db.session.commit()
        flash(f"Status do Pedido #{order.id} atualizado para '{new_status}'.", "success")
    else:
        flash("Status selecionado inválido para expedição.", "warning")

    return redirect(url_for("seller.seller_orders"))