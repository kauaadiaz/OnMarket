from decimal import Decimal
from app.models import Product, Order, OrderItem


class AnalyticsService:
    @staticmethod
    def get_seller_metrics(seller_id: int) -> dict:
        seller_products = Product.query.filter_by(seller_id=seller_id).all()
        total_products = len(seller_products)
        low_stock_products = [p for p in seller_products if p.stock_quantity <= 5]

        sold_items = (
            OrderItem.query.join(Product)
            .join(Order)
            .filter(
                Product.seller_id == seller_id,
                Order.status != "Cancelado",
            )
            .all()
        )

        total_revenue = sum(
            (Decimal(str(item.unit_price_at_purchase)) * item.quantity for item in sold_items),
            Decimal("0.00"),
        )
        total_units_sold = sum(item.quantity for item in sold_items)
        unique_orders_count = len({item.order_id for item in sold_items})

        average_ticket = (
            (total_revenue / unique_orders_count).quantize(Decimal("0.01"))
            if unique_orders_count > 0
            else Decimal("0.00")
        )

        product_performance = {}
        for item in sold_items:
            pid = item.product_id
            if pid not in product_performance:
                product_performance[pid] = {
                    "product_name": item.product.name if item.product else f"Produto #{pid}",
                    "units_sold": 0,
                    "revenue": Decimal("0.00"),
                }
            product_performance[pid]["units_sold"] += item.quantity
            product_performance[pid]["revenue"] += (
                Decimal(str(item.unit_price_at_purchase)) * item.quantity
            )

        top_products = sorted(
            product_performance.values(),
            key=lambda x: x["revenue"],
            reverse=True,
        )[:5]

        return {
            "total_products": total_products,
            "low_stock_count": len(low_stock_products),
            "low_stock_products": low_stock_products,
            "total_revenue": total_revenue.quantize(Decimal("0.01")),
            "total_units_sold": total_units_sold,
            "unique_orders_count": unique_orders_count,
            "average_ticket": average_ticket,
            "top_products": top_products,
        }