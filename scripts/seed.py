from datetime import datetime, timezone
from decimal import Decimal

from app import create_app, db
from app.models import User, Category, Product, ensure_default_categories


def run_seed() -> None:
    app = create_app("development")
    with app.app_context():
        db.create_all()

        # 1. Garante as 4 categorias principais previstas no seminário
        ensure_default_categories()

        cat_alimentos = Category.query.filter_by(name="Alimentos").first()
        cat_roupas = Category.query.filter_by(name="Roupas").first()
        cat_eletronicos = Category.query.filter_by(name="Eletrônicos").first()
        cat_acessorios = Category.query.filter_by(name="Acessórios").first()

        # 2. Cria Administrador padrão se ainda não existir
        admin_user = User.query.filter_by(email="admin@vitrinelocal.com.br").first()
        if not admin_user:
            admin_user = User(
                name="Administrador Plataforma",
                email="admin@vitrinelocal.com.br",
                phone="(11) 99999-0001",
                address="Central Administrativa - Centro",
                role="administrador",
                lgpd_consent=True,
                lgpd_consent_at=datetime.now(timezone.utc),
            )
            admin_user.set_password("Admin@123")
            db.session.add(admin_user)

        # 3. Cria Vendedor Local padrão se ainda não existir
        seller_user = User.query.filter_by(email="vendedor@vitrinelocal.com.br").first()
        if not seller_user:
            seller_user = User(
                name="Ateliê & Sabores da Região",
                email="vendedor@vitrinelocal.com.br",
                phone="(11) 98888-1122",
                address="Rua do Comércio Local, 145 - Bairro Novo",
                role="vendedor",
                lgpd_consent=True,
                lgpd_consent_at=datetime.now(timezone.utc),
            )
            seller_user.set_password("Vendedor@123")
            db.session.add(seller_user)

        # 4. Cria Consumidor padrão se ainda não existir
        buyer_user = User.query.filter_by(email="comprador@vitrinelocal.com.br").first()
        if not buyer_user:
            buyer_user = User(
                name="Mariana Silva",
                email="comprador@vitrinelocal.com.br",
                phone="(11) 97777-3344",
                address="Av. das Flores, 500, Apto 12 - Jardim Europa",
                role="comprador",
                lgpd_consent=True,
                lgpd_consent_at=datetime.now(timezone.utc),
            )
            buyer_user.set_password("Comprador@123")
            db.session.add(buyer_user)

        db.session.flush()

        # 5. Popula produtos iniciais caso o catálogo esteja vazio
        if Product.query.count() == 0:
            sample_products = [
                Product(
                    name="Mel Orgânico Silvestre 500g",
                    description="Mel puro colhido artesanalmente por produtores locais, sem aditivos químicos.",
                    price=Decimal("32.50"),
                    stock_quantity=20,
                    category_id=cat_alimentos.id,
                    seller_id=seller_user.id,
                    image_url="https://images.unsplash.com/photo-1587049352846-4a222e784d38?auto=format&fit=crop&w=600&q=80",
                ),
                Product(
                    name="Camiseta Algodão Sustentável",
                    description="Confeccionada por oficina de costura local com malha 100% algodão macio.",
                    price=Decimal("64.90"),
                    stock_quantity=15,
                    category_id=cat_roupas.id,
                    seller_id=seller_user.id,
                    image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=600&q=80",
                ),
                Product(
                    name="Fone de Ouvido Sem Fio Bluetooth",
                    description="Bateria de longa duração, microfone integrado e estojo de carregamento rápido.",
                    price=Decimal("129.00"),
                    stock_quantity=10,
                    category_id=cat_eletronicos.id,
                    seller_id=seller_user.id,
                    image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=600&q=80",
                ),
                Product(
                    name="Ecobag Artesanal Bordada à Mão",
                    description="Bolsa reutilizável reforçada com bordado exclusivo feito por artesãos da região.",
                    price=Decimal("39.90"),
                    stock_quantity=25,
                    category_id=cat_acessorios.id,
                    seller_id=seller_user.id,
                    image_url="https://images.unsplash.com/photo-1597484661643-2f5fef640dd1?auto=format&fit=crop&w=600&q=80",
                ),
            ]
            db.session.add_all(sample_products)

        db.session.commit()
        print("Banco de dados populado com sucesso!")
        print("-> Admin:     admin@vitrinelocal.com.br     | Senha: Admin@123")
        print("-> Vendedor:  vendedor@vitrinelocal.com.br  | Senha: Vendedor@123")
        print("-> Comprador: comprador@vitrinelocal.com.br | Senha: Comprador@123")


if __name__ == "__main__":
    run_seed()