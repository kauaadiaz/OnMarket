from decimal import Decimal
import pytest

from app import create_app, db
from app.models import (
    User,
    Category,
    Product,
    Order,
    OrderItem,
    Payment,
    ensure_default_categories,
)


@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        ensure_default_categories()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _create_user(name: str, email: str, password: str, role: str) -> User:
    user = User(
        name=name,
        email=email,
        phone="(11) 99999-9999",
        address="Rua Teste, 100",
        role=role,
        lgpd_consent=True,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def test_password_hashing_and_lgpd_registration(client, app):
    resp_no_lgpd = client.post(
        "/auth/cadastro",
        data={
            "name": "Carlos Souza",
            "email": "carlos@teste.com",
            "password": "SenhaForte123",
            "confirm_password": "SenhaForte123",
            "phone": "11988887777",
            "address": "Av. Brasil, 200",
            "role": "comprador",
        },
        follow_redirects=True,
    )
    assert b"Termo de Privacidade" in resp_no_lgpd.data

    client.post(
        "/auth/cadastro",
        data={
            "name": "Carlos Souza",
            "email": "carlos@teste.com",
            "password": "SenhaForte123",
            "confirm_password": "SenhaForte123",
            "phone": "11988887777",
            "address": "Av. Brasil, 200",
            "role": "comprador",
            "lgpd_consent": "on",
        },
        follow_redirects=True,
    )

    with app.app_context():
        saved = User.query.filter_by(email="carlos@teste.com").first()
        assert saved is not None
        assert saved.password_hash != "SenhaForte123"
        assert saved.check_password("SenhaForte123") is True
        assert saved.lgpd_consent is True


def test_rbac_access_control(client, app):
    with app.app_context():
        _create_user("Comprador Teste", "buyer@teste.com", "Senha123", "comprador")

    client.post(
        "/auth/login",
        data={"email": "buyer@teste.com", "password": "Senha123"},
        follow_redirects=True,
    )

    resp_seller = client.get("/vendedor/painel", follow_redirects=True)
    assert b"Acesso restrito" in resp_seller.data

    resp_admin = client.get("/admin/painel")
    assert resp_admin.status_code == 403


def test_checkout_stock_reduction_and_price_freeze(client, app):
    with app.app_context():
        seller = _create_user("Loja Local", "seller@teste.com", "Senha123", "vendedor")
        buyer = _create_user("Cliente Local", "cliente@teste.com", "Senha123", "comprador")
        cat = Category.query.filter_by(name="Alimentos").first()

        product = Product(
            name="Geleia Caseira",
            description="Geleia natural de morango",
            price=Decimal("50.00"),
            stock_quantity=10,
            category_id=cat.id,
            seller_id=seller.id,
        )
        db.session.add(product)
        db.session.commit()
        product_id = product.id
        buyer_id = buyer.id

    client.post(
        "/auth/login",
        data={"email": "cliente@teste.com", "password": "Senha123"},
        follow_redirects=True,
    )

    client.post(f"/comprador/carrinho/adicionar/{product_id}", data={"quantity": 2})
    client.post(
        "/comprador/checkout",
        data={
            "shipping_address": "Rua das Acácias, 45",
            "payment_method": "Pix",
        },
        follow_redirects=True,
    )

    with app.app_context():
        updated_product = db.session.get(Product, product_id)
        assert updated_product.stock_quantity == 8

        order = Order.query.filter_by(buyer_id=buyer_id).first()
        assert order is not None
        assert order.status == "Pago"
        assert order.items[0].unit_price_at_purchase == Decimal("50.00")

        updated_product.price = Decimal("80.00")
        db.session.commit()

        persisted_item = db.session.get(OrderItem, order.items[0].id)
        assert persisted_item.unit_price_at_purchase == Decimal("50.00")


def test_payment_blocks_raw_credit_card_numbers(app):
    with app.app_context():
        buyer = _create_user("Teste Card", "card@teste.com", "Senha123", "comprador")
        order = Order(buyer_id=buyer.id, total_amount=Decimal("100.00"), status="Pendente")
        db.session.add(order)
        db.session.flush()

        with pytest.raises(ValueError, match="VIOLAÇÃO DE SEGURANÇA BLOQUEADA"):
            Payment(
                order_id=order.id,
                amount=Decimal("100.00"),
                payment_method="Cartão de Crédito",
                transaction_status="Aprovado",
                external_reference="4532015112830366",
            )
        db.session.rollback()