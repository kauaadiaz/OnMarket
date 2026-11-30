"""
Modelagem Relacional Completa da Plataforma de Vendas Online (Flask + SQLAlchemy + MySQL).
Localização do arquivo: flask_marketplace/app/models.py

Contém exatamente as 6 tabelas especificadas no projeto:
1. Users (Usuários: comprador, vendedor ou administrador)
2. Categories (Categorias: Roupas, Eletrônicos, Alimentos, Acessórios, etc.)
3. Products (Produtos vinculados à categoria e ao vendedor responsável)
4. Orders (Pedidos vinculados ao comprador)
5. Order_Items (Itens do pedido com preço congelado no momento da compra)
6. Payments (Pagamentos vinculados ao pedido, sem armazenamento de dados sensíveis de cartões)
"""

import re
from datetime import datetime, timezone
from decimal import Decimal
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, Index
from sqlalchemy.orm import validates
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


# ==============================================================================
# CONSTANTES DE DOMÍNIO E INTEGRIDADE
# ==============================================================================
VALID_USER_ROLES = ("comprador", "vendedor", "administrador")

DEFAULT_CATEGORIES = (
    ("Roupas", "Vestuário masculino, feminino, infantil, calçados e moda local."),
    ("Eletrônicos", "Dispositivos eletrônicos, informática, áudio, vídeo e utilidades."),
    ("Alimentos", "Alimentos artesanais, hortifruti, doces, bebidas e gastronomia local."),
    ("Acessórios", "Bolsas, bijuterias, relógios, artesanato e artigos diversos."),
)

VALID_ORDER_STATUSES = (
    "Pendente",
    "Pago",
    "Em separação",
    "Enviado",
    "Entregue",
    "Cancelado",
)

VALID_PAYMENT_METHODS = (
    "Pix",
    "Boleto",
    "Cartão de Crédito",
    "Cartão de Débito",
)

VALID_TRANSACTION_STATUSES = (
    "Aguardando",
    "Aprovado",
    "Recusado",
    "Estornado",
)


# ==============================================================================
# 1. TABELA DE USUÁRIOS (Users)
# ==============================================================================
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    address = db.Column(db.Text, nullable=False)
    role = db.Column(db.String(20), nullable=False, default="comprador", index=True)

    # Campos de Governança, Segurança e Conformidade LGPD
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)
    lgpd_consent = db.Column(db.Boolean, nullable=False, default=True)
    lgpd_consent_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('comprador', 'vendedor', 'administrador')",
            name="ck_users_valid_role",
        ),
    )

    # Relacionamentos:
    products = db.relationship(
        "Product",
        back_populates="seller",
        lazy="dynamic",
        cascade="all, delete-orphan",
        foreign_keys="Product.seller_id",
    )

    orders = db.relationship(
        "Order",
        back_populates="buyer",
        lazy="dynamic",
        foreign_keys="Order.buyer_id",
    )

    @property
    def user_type(self) -> str:
        return self.role

    @user_type.setter
    def user_type(self, value: str) -> None:
        self.role = value

    @property
    def is_active(self) -> bool:
        return bool(self.is_active_account)

    def set_password(self, raw_password: str) -> None:
        if not raw_password or len(raw_password.strip()) < 6:
            raise ValueError("A senha deve conter no mínimo 6 caracteres.")
        self.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password: str) -> bool:
        if not self.password_hash or not raw_password:
            return False
        return check_password_hash(self.password_hash, raw_password)

    def is_buyer(self) -> bool:
        return self.role == "comprador"

    def is_seller(self) -> bool:
        return self.role == "vendedor"

    def is_admin(self) -> bool:
        return self.role == "administrador"

    @validates("email")
    def validate_email(self, key: str, email_value: str) -> str:
        if not email_value or "@" not in email_value:
            raise ValueError("Informe um endereço de e-mail válido.")
        return email_value.strip().lower()

    @validates("role")
    def validate_role(self, key: str, role_value: str) -> str:
        normalized = (role_value or "").strip().lower()
        if normalized not in VALID_USER_ROLES:
            raise ValueError(
                f"Tipo de usuário inválido: '{role_value}'. "
                f"Valores permitidos: {', '.join(VALID_USER_ROLES)}."
            )
        return normalized

    @validates("name", "phone", "address")
    def validate_non_empty_fields(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError(f"O campo '{key}' é obrigatório e não pode estar vazio.")
        return value.strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "role": self.role,
            "is_active": self.is_active_account,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<User id={self.id} email='{self.email}' role='{self.role}'>"


# ==============================================================================
# 2. TABELA DE CATEGORIAS (Categories)
# ==============================================================================
class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255), nullable=True)

    products = db.relationship(
        "Product",
        back_populates="category",
        lazy="dynamic",
    )

    @validates("name")
    def validate_name(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("O nome da categoria não pode estar vazio.")
        return value.strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }

    def __repr__(self) -> str:
        return f"<Category id={self.id} name='{self.name}'>"


# ==============================================================================
# 3. TABELA DE PRODUTOS (Products)
# ==============================================================================
class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(
        db.String(255),
        nullable=True,
        default="https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80",
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    seller_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_positive_price"),
        CheckConstraint("stock_quantity >= 0", name="ck_products_non_negative_stock"),
        Index("idx_products_category_active", "category_id", "is_active"),
    )

    category = db.relationship("Category", back_populates="products")
    seller = db.relationship("User", back_populates="products", foreign_keys=[seller_id])
    order_items = db.relationship("OrderItem", back_populates="product", lazy="dynamic")

    @property
    def image_filename(self) -> str:
        return self.image_url

    @image_filename.setter
    def image_filename(self, value: str) -> None:
        self.image_url = value

    @property
    def in_stock(self) -> bool:
        return self.stock_quantity > 0 and self.is_active

    @validates("name", "description")
    def validate_text_fields(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError(f"O campo '{key}' do produto é obrigatório.")
        return value.strip()

    @validates("price")
    def validate_price(self, key: str, value) -> Decimal:
        decimal_price = Decimal(str(value))
        if decimal_price <= Decimal("0.00"):
            raise ValueError("O preço do produto deve ser maior que zero.")
        return decimal_price.quantize(Decimal("0.01"))

    @validates("stock_quantity")
    def validate_stock_quantity(self, key: str, value: int) -> int:
        int_stock = int(value)
        if int_stock < 0:
            raise ValueError("A quantidade em estoque não pode ser negativa.")
        return int_stock

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": float(self.price),
            "stock_quantity": self.stock_quantity,
            "image_url": self.image_url,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "seller_id": self.seller_id,
            "seller_name": self.seller.name if self.seller else None,
            "is_active": self.is_active,
        }

    def __repr__(self) -> str:
        return (
            f"<Product id={self.id} name='{self.name}' "
            f"price={self.price} stock={self.stock_quantity} seller_id={self.seller_id}>"
        )


# ==============================================================================
# 4. TABELA DE PEDIDOS (Orders)
# ==============================================================================
class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    buyer_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    order_date = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    status = db.Column(db.String(30), nullable=False, default="Pendente", index=True)

    shipping_address = db.Column(db.Text, nullable=True)
    tracking_code = db.Column(db.String(80), nullable=True)

    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_orders_non_negative_total"),
        CheckConstraint(
            "status IN ('Pendente', 'Pago', 'Em separação', 'Enviado', 'Entregue', 'Cancelado')",
            name="ck_orders_valid_status",
        ),
    )

    buyer = db.relationship("User", back_populates="orders", foreign_keys=[buyer_id])
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="joined",
    )
    payments = db.relationship(
        "Payment",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    @property
    def created_at(self) -> datetime:
        return self.order_date

    @created_at.setter
    def created_at(self, value: datetime) -> None:
        self.order_date = value

    def recalculate_total(self) -> Decimal:
        total = sum(
            (Decimal(str(item.unit_price_at_purchase)) * item.quantity for item in self.items),
            Decimal("0.00"),
        )
        self.total_amount = total.quantize(Decimal("0.01"))
        return self.total_amount

    @validates("status")
    def validate_status(self, key: str, value: str) -> str:
        clean_status = (value or "").strip()
        if clean_status not in VALID_ORDER_STATUSES:
            raise ValueError(
                f"Status de pedido inválido: '{value}'. "
                f"Permitidos: {', '.join(VALID_ORDER_STATUSES)}."
            )
        return clean_status

    @validates("total_amount")
    def validate_total_amount(self, key: str, value) -> Decimal:
        decimal_total = Decimal(str(value))
        if decimal_total < Decimal("0.00"):
            raise ValueError("O valor total do pedido não pode ser negativo.")
        return decimal_total.quantize(Decimal("0.01"))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "buyer_id": self.buyer_id,
            "buyer_name": self.buyer.name if self.buyer else None,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "total_amount": float(self.total_amount),
            "status": self.status,
            "shipping_address": self.shipping_address,
            "tracking_code": self.tracking_code,
            "items": [item.to_dict() for item in self.items],
            "payments": [payment.to_dict() for payment in self.payments],
        }

    def __repr__(self) -> str:
        return (
            f"<Order id={self.id} buyer_id={self.buyer_id} "
            f"total={self.total_amount} status='{self.status}'>"
        )


# ==============================================================================
# 5. TABELA DE ITENS DO PEDIDO (Order_Items)
# ==============================================================================
class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    quantity = db.Column(db.Integer, nullable=False)
    unit_price_at_purchase = db.Column(db.Numeric(10, 2), nullable=False)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_order_items_positive_quantity"),
        CheckConstraint(
            "unit_price_at_purchase > 0",
            name="ck_order_items_positive_unit_price",
        ),
    )

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product", back_populates="order_items")

    @property
    def subtotal(self) -> Decimal:
        return (Decimal(str(self.unit_price_at_purchase)) * self.quantity).quantize(
            Decimal("0.01")
        )

    @validates("quantity")
    def validate_quantity(self, key: str, value: int) -> int:
        int_qty = int(value)
        if int_qty <= 0:
            raise ValueError("A quantidade do item no pedido deve ser maior que zero.")
        return int_qty

    @validates("unit_price_at_purchase")
    def validate_unit_price(self, key: str, value) -> Decimal:
        decimal_price = Decimal(str(value))
        if decimal_price <= Decimal("0.00"):
            raise ValueError("O preço unitário no momento da compra deve ser maior que zero.")
        return decimal_price.quantize(Decimal("0.01"))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else None,
            "seller_id": self.product.seller_id if self.product else None,
            "seller_name": (
                self.product.seller.name
                if self.product and self.product.seller
                else None
            ),
            "quantity": self.quantity,
            "unit_price_at_purchase": float(self.unit_price_at_purchase),
            "subtotal": float(self.subtotal),
        }

    def __repr__(self) -> str:
        return (
            f"<OrderItem id={self.id} order_id={self.order_id} "
            f"product_id={self.product_id} qty={self.quantity} "
            f"unit_price={self.unit_price_at_purchase}>"
        )


# ==============================================================================
# 6. TABELA DE PAGAMENTOS (Payments)
# ==============================================================================
class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(40), nullable=False)
    transaction_status = db.Column(
        db.String(30),
        nullable=False,
        default="Aguardando",
        index=True,
    )
    external_reference = db.Column(db.String(120), nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_payments_positive_amount"),
        CheckConstraint(
            "payment_method IN ('Pix', 'Boleto', 'Cartão de Crédito', 'Cartão de Débito')",
            name="ck_payments_valid_method",
        ),
        CheckConstraint(
            "transaction_status IN ('Aguardando', 'Aprovado', 'Recusado', 'Estornado')",
            name="ck_payments_valid_status",
        ),
    )

    order = db.relationship("Order", back_populates="payments")

    @validates("amount")
    def validate_amount(self, key: str, value) -> Decimal:
        decimal_amount = Decimal(str(value))
        if decimal_amount <= Decimal("0.00"):
            raise ValueError("O valor do pagamento deve ser maior que zero.")
        return decimal_amount.quantize(Decimal("0.01"))

    @validates("payment_method")
    def validate_payment_method(self, key: str, value: str) -> str:
        clean_method = (value or "").strip()
        if clean_method not in VALID_PAYMENT_METHODS:
            raise ValueError(
                f"Método de pagamento inválido: '{value}'. "
                f"Permitidos: {', '.join(VALID_PAYMENT_METHODS)}."
            )
        return clean_method

    @validates("transaction_status")
    def validate_transaction_status(self, key: str, value: str) -> str:
        clean_status = (value or "").strip()
        if clean_status not in VALID_TRANSACTION_STATUSES:
            raise ValueError(
                f"Situação da transação inválida: '{value}'. "
                f"Permitidos: {', '.join(VALID_TRANSACTION_STATUSES)}."
            )
        return clean_status

    @validates("external_reference")
    def validate_no_sensitive_card_data(self, key: str, value: str) -> str:
        if not value:
            return value
        digits_only = re.sub(r"[\s\-]", "", value)
        if re.fullmatch(r"\d{13,19}", digits_only):
            raise ValueError(
                "VIOLAÇÃO DE SEGURANÇA BLOQUEADA: Dados sensíveis de cartões não podem "
                "ser armazenados na plataforma."
            )
        return value.strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "amount": float(self.amount),
            "payment_method": self.payment_method,
            "transaction_status": self.transaction_status,
            "external_reference": self.external_reference,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Payment id={self.id} order_id={self.order_id} "
            f"method='{self.payment_method}' amount={self.amount} "
            f"status='{self.transaction_status}'>"
        )


# ==============================================================================
# FUNÇÃO UTILITÁRIA DE INICIALIZAÇÃO DAS CATEGORIAS PADRÃO
# ==============================================================================
def ensure_default_categories() -> list[Category]:
    created_or_found = []
    for name, description in DEFAULT_CATEGORIES:
        category = Category.query.filter_by(name=name).first()
        if not category:
            category = Category(name=name, description=description)
            db.session.add(category)
        created_or_found.append(category)
    db.session.commit()
    return created_or_found