from app.models import Product, Order, OrderItem


class RecommendationEngine:
    @staticmethod
    def get_related_products(current_product: Product, limit: int = 4) -> list[Product]:
        same_category = (
            Product.query.filter(
                Product.category_id == current_product.category_id,
                Product.id != current_product.id,
                Product.is_active.is_(True),
                Product.stock_quantity > 0,
            )
            .order_by(Product.created_at.desc())
            .limit(limit)
            .all()
        )
        if len(same_category) >= limit:
            return same_category

        existing_ids = [current_product.id] + [p.id for p in same_category]
        fallback = (
            Product.query.filter(
                ~Product.id.in_(existing_ids),
                Product.is_active.is_(True),
                Product.stock_quantity > 0,
            )
            .order_by(Product.created_at.desc())
            .limit(limit - len(same_category))
            .all()
        )
        return same_category + fallback

    @staticmethod
    def get_personalized_for_buyer(buyer_id: int = None, limit: int = 4) -> list[Product]:
        if buyer_id:
            recent_items = (
                OrderItem.query.join(Order)
                .filter(Order.buyer_id == buyer_id)
                .order_by(Order.order_date.desc())
                .limit(10)
                .all()
            )
            preferred_categories = list(
                {item.product.category_id for item in recent_items if item.product}
            )
            if preferred_categories:
                recommended = (
                    Product.query.filter(
                        Product.category_id.in_(preferred_categories),
                        Product.is_active.is_(True),
                        Product.stock_quantity > 0,
                    )
                    .order_by(Product.created_at.desc())
                    .limit(limit)
                    .all()
                )
                if recommended:
                    return recommended

        return (
            Product.query.filter(Product.is_active.is_(True), Product.stock_quantity > 0)
            .order_by(Product.created_at.desc())
            .limit(limit)
            .all()
        )