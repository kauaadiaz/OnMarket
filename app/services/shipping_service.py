import uuid
from decimal import Decimal


class ShippingService:
    @staticmethod
    def calculate_shipping(destination_address: str, subtotal: Decimal) -> dict:
        subtotal_dec = Decimal(str(subtotal))
        if subtotal_dec >= Decimal("150.00"):
            return {
                "shipping_cost": Decimal("0.00"),
                "estimated_days": 2,
                "modality": "Entrega Local Parceira (Frete Grátis)",
            }
        return {
            "shipping_cost": Decimal("12.90"),
            "estimated_days": 3,
            "modality": "Entrega Expressa Regional",
        }

    @staticmethod
    def generate_tracking_code(order_id: int) -> str:
        random_code = uuid.uuid4().hex[:6].upper()
        return f"BR{order_id:05d}{random_code}LP"

    @staticmethod
    def get_tracking_timeline(order_status: str, tracking_code: str = None) -> list[dict]:
        return [
            {"step": "Pedido Recebido", "done": True},
            {"step": "Pagamento Confirmado", "done": order_status in ("Pago", "Em separação", "Enviado", "Entregue")},
            {"step": "Em Separação pelo Vendedor Local", "done": order_status in ("Em separação", "Enviado", "Entregue")},
            {"step": f"Enviado ({tracking_code or 'Aguardando postagem'})", "done": order_status in ("Enviado", "Entregue")},
            {"step": "Entregue ao Consumidor", "done": order_status == "Entregue"},
        ]