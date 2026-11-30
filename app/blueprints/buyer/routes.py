from decimal import Decimal
from flask import Blueprint, render_template, session, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user

from app import db
from app.decorators import buyer_required
from app.models import Product, Order, OrderItem, Payment, VALID_PAYMENT_METHODS
from app.services.payment_gateway import PaymentGatewayService
from app.services.shipping_service import ShippingService

buyer_bp = Blueprint("buyer", __name__)


def _get_session_cart() -> dict[str, int]:
    cart = session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}
    return cart


def _build_cart_details() -> tuple[list[dict], Decimal]:
    cart = _get_session_cart()
    detailed_items = []
    subtotal = Decimal("0.00")

    for prod_id_str, qty in list(cart.items()):
        product = db.session.get(Product, int(prod_id_str))
        if not product or not product.is_active or product.stock_quantity <= 0:
            cart.pop(prod_id_str, None)
            continue

        valid_qty = max(1, min(int(qty), product.stock_quantity))
        cart[prod_id_str] = valid_qty

        item_subtotal = (Decimal(str(product.price)) * valid_qty).quantize(Decimal("0.01"))
        subtotal += item_subtotal

        detailed_items.append({
            "product": product,
            "quantity": valid_qty,
            "subtotal": item_subtotal,
        })

    session["cart"] = cart
    session.modified = True
    return detailed_items, subtotal.quantize(Decimal("0.01"))


@buyer_bp.route("/carrinho")
def view_cart():
    items, subtotal = _build_cart_details()
    address = current_user.address if current_user.is_authenticated else "Região Local"
    shipping_info = ShippingService.calculate_shipping(address, subtotal) if items else {
        "shipping_cost": Decimal("0.00"),
        "estimated_days": 0,
        "modality": "Adicione produtos ao carrinho",
    }
    grand_total = (subtotal + shipping_info["shipping_cost"]).quantize(Decimal("0.01"))

    return render_template(
        "buyer/cart.html",
        cart_items=items,
        subtotal=subtotal,
        shipping_info=shipping_info,
        grand_total=grand_total,
    )


@buyer_bp.route("/carrinho/adicionar/<int:product_id>", methods=["POST"])
def add_to_cart(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        flash("Este produto não está disponível no momento.", "danger")
        return redirect(url_for("main.index"))

    if product.stock_quantity <= 0:
        flash(f"O produto '{product.name}' está com estoque esgotado.", "warning")
        return redirect(url_for("main.product_detail", product_id=product.id))

    requested_qty = max(1, request.form.get("quantity", 1, type=int))
    cart = _get_session_cart()
    key = str(product.id)
    current_qty = int(cart.get(key, 0))

    new_qty = current_qty + requested_qty
    if new_qty > product.stock_quantity:
        new_qty = product.stock_quantity
        flash(
            f"Quantidade ajustada para o limite máximo disponível em estoque ({product.stock_quantity} un.).",
            "info",
        )
    else:
        flash(f"'{product.name}' foi adicionado ao seu carrinho!", "success")

    cart[key] = new_qty
    session["cart"] = cart
    session.modified = True

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({
            "status": "success",
            "cart_count": sum(cart.values()),
            "message": f"{product.name} adicionado ao carrinho!",
        })

    return redirect(url_for("buyer.view_cart"))


@buyer_bp.route("/carrinho/atualizar", methods=["POST"])
def update_cart():
    product_id = request.form.get("product_id", type=int)
    quantity = request.form.get("quantity", 1, type=int)

    cart = _get_session_cart()
    key = str(product_id)

    if key in cart:
        product = db.session.get(Product, product_id)
        if not product or quantity <= 0:
            cart.pop(key, None)
            flash("Item removido do carrinho.", "info")
        else:
            if quantity > product.stock_quantity:
                quantity = product.stock_quantity
                flash(f"Estoque máximo disponível para '{product.name}' é {quantity} un.", "warning")
            cart[key] = quantity

        session["cart"] = cart
        session.modified = True

    return redirect(url_for("buyer.view_cart"))


@buyer_bp.route("/carrinho/remover/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id: int):
    cart = _get_session_cart()
    cart.pop(str(product_id), None)
    session["cart"] = cart
    session.modified = True
    flash("Produto removido do carrinho.", "info")
    return redirect(url_for("buyer.view_cart"))


@buyer_bp.route("/checkout", methods=["GET", "POST"])
@login_required
@buyer_required
def checkout():
    items, subtotal = _build_cart_details()
    if not items:
        flash("Seu carrinho está vazio. Adicione produtos antes de finalizar o pedido.", "warning")
        return redirect(url_for("main.index"))

    shipping_address = (
        request.form.get("shipping_address", "").strip()
        if request.method == "POST"
        else current_user.address
    ) or current_user.address

    shipping_info = ShippingService.calculate_shipping(shipping_address, subtotal)
    grand_total = (subtotal + shipping_info["shipping_cost"]).quantize(Decimal("0.01"))

    if request.method == "POST":
        payment_method = request.form.get("payment_method", "Pix").strip()
        if payment_method not in VALID_PAYMENT_METHODS:
            flash("Selecione um método de pagamento válido.", "danger")
            return redirect(url_for("buyer.checkout"))

        try:
            new_order = Order(
                buyer_id=current_user.id,
                total_amount=grand_total,
                status="Pendente",
                shipping_address=shipping_address,
                tracking_code=ShippingService.generate_tracking_code(0),
            )
            db.session.add(new_order)
            db.session.flush()

            new_order.tracking_code = ShippingService.generate_tracking_code(new_order.id)

            for entry in items:
                product: Product = entry["product"]
                qty: int = entry["quantity"]

                if product.stock_quantity < qty:
                    raise ValueError(
                        f"Estoque insuficiente para '{product.name}'. "
                        f"Disponível: {product.stock_quantity} un."
                    )

                product.stock_quantity -= qty

                order_item = OrderItem(
                    order_id=new_order.id,
                    product_id=product.id,
                    quantity=qty,
                    unit_price_at_purchase=Decimal(str(product.price)),
                )
                db.session.add(order_item)

            gateway_result = PaymentGatewayService.process_payment(
                order_id=new_order.id,
                amount=grand_total,
                payment_method=payment_method,
                payer_email=current_user.email,
            )

            new_order.status = gateway_result["order_status"]

            payment_record = Payment(
                order_id=new_order.id,
                amount=grand_total,
                payment_method=payment_method,
                transaction_status=gateway_result["transaction_status"],
                external_reference=gateway_result["external_reference"],
            )
            db.session.add(payment_record)

            db.session.commit()

            session.pop("cart", None)
            session.modified = True

            flash(
                f"Pedido #{new_order.id} realizado com sucesso! {gateway_result['instructions']}",
                "success",
            )
            return redirect(url_for("buyer.my_orders"))

        except ValueError as err:
            db.session.rollback()
            flash(str(err), "danger")
            return redirect(url_for("buyer.view_cart"))
        except Exception:
            db.session.rollback()
            flash(
                "Ocorreu um erro ao processar seu pedido. Nenhuma cobrança foi efetuada.",
                "danger",
            )
            return redirect(url_for("buyer.view_cart"))

    return render_template(
        "buyer/checkout.html",
        cart_items=items,
        subtotal=subtotal,
        shipping_info=shipping_info,
        grand_total=grand_total,
        payment_methods=VALID_PAYMENT_METHODS,
    )


@buyer_bp.route("/minhas-compras")
@login_required
@buyer_required
def my_orders():
    orders = (
        Order.query.filter_by(buyer_id=current_user.id)
        .order_by(Order.order_date.desc())
        .all()
    )

    orders_with_timeline = []
    for order in orders:
        timeline = ShippingService.get_tracking_timeline(order.status, order.tracking_code)
        orders_with_timeline.append({"order": order, "timeline": timeline})

    return render_template("buyer/my_orders.html", orders_data=orders_with_timeline)


@buyer_bp.route("/pedido/<int:order_id>/confirmar-recebimento", methods=["POST"])
@login_required
@buyer_required
def confirm_delivery(order_id: int):
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != current_user.id:
        flash("Pedido não localizado.", "danger")
        return redirect(url_for("buyer.my_orders"))

    if order.status in ("Pago", "Em separação", "Enviado"):
        order.status = "Entregue"
        db.session.commit()
        flash(f"Recebimento do Pedido #{order.id} confirmado! Obrigado por apoiar os empreendedores locais.", "success")

    return redirect(url_for("buyer.my_orders"))