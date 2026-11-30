from sqlalchemy import or_
from app.models import Product, Category, User

SYNONYM_MAP = {
    "celular": ["smartphone", "telefone", "eletrônicos", "carregador", "fone"],
    "roupa": ["camisa", "camiseta", "calça", "vestido", "blusa", "moda", "roupas"],
    "comida": ["alimento", "alimentos", "doce", "caseiro", "artesanal", "lanche", "café"],
    "presente": ["acessórios", "relógio", "bolsa", "colar", "artesanato", "kit"],
    "computador": ["notebook", "mouse", "teclado", "monitor", "eletrônicos"],
}


class AISearchService:
    @staticmethod
    def expand_query_terms(raw_query: str) -> list[str]:
        if not raw_query or not raw_query.strip():
            return []
        base_term = raw_query.strip().lower()
        terms = {base_term}
        for word in base_term.split():
            if len(word) >= 3:
                terms.add(word)
            for key, synonyms in SYNONYM_MAP.items():
                if word in key or key in word or word in synonyms:
                    terms.update(synonyms)
                    terms.add(key)
        return list(terms)

    @staticmethod
    def search_catalog(
        search_query: str = "",
        category_id: int = None,
        min_price: float = None,
        max_price: float = None,
        sort_by: str = "recent",
    ):
        query = (
            Product.query.join(Category)
            .join(User, Product.seller_id == User.id)
            .filter(Product.is_active.is_(True), User.is_active_account.is_(True))
        )
        if category_id:
            query = query.filter(Product.category_id == category_id)
        if search_query and search_query.strip():
            expanded_terms = AISearchService.expand_query_terms(search_query)
            conditions = []
            for term in expanded_terms:
                like_pattern = f"%{term}%"
                conditions.append(Product.name.ilike(like_pattern))
                conditions.append(Product.description.ilike(like_pattern))
                conditions.append(Category.name.ilike(like_pattern))
                conditions.append(User.name.ilike(like_pattern))
            query = query.filter(or_(*conditions))
        if min_price is not None and min_price >= 0:
            query = query.filter(Product.price >= min_price)
        if max_price is not None and max_price > 0:
            query = query.filter(Product.price <= max_price)
        if sort_by == "price_asc":
            query = query.order_by(Product.price.asc())
        elif sort_by == "price_desc":
            query = query.order_by(Product.price.desc())
        elif sort_by == "name_asc":
            query = query.order_by(Product.name.asc())
        else:
            query = query.order_by(Product.created_at.desc())
        return query.all()