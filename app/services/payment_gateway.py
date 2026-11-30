import uuid
from decimal import Decimal
from datetime import datetime, timezone


class PaymentGatewayService:
    @staticmethod
    def process_payment(
        order_id: int,
        amount: Decimal,
        payment_method: str,
        payer_email: str,
        card_token: str = None,
    ) -> dict:
        normalized_amount = Decimal(str(amount)).quantize(Decimal("0.01"))
        timestamp_tag = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        unique_suffix = uuid.uuid4().hex[:10].upper()

        if payment_method == "Pix":
            external_ref = f"PIX-{order_id}-{timestamp_tag}-{unique_suffix}"
            pix_copy_paste = (
                f"00020126580014BR.GOV.BCB.PIX0136{uuid.uuid4()}"
                f"520400005303986540{normalized_amount}5802BR5918MARKETPLACE_LOCAL6009SAO_PAULO"
            )
            return {
                "transaction_status": "Aprovado",
                "order_status": "Pago",
                "external_reference": external_ref,
                "instructions": "Pagamento via Pix confirmado instantaneamente pelo provedor.",
                "pix_payload": pix_copy_paste,
            }

        if payment_method in ("Cartão de Crédito", "Cartão de Débito"):
            safe_token_hash = (card_token or unique_suffix)[-8:]
            external_ref = f"CARD-TOK-{order_id}-{safe_token_hash}-{unique_suffix}"
            return {
                "transaction_status": "Aprovado",
                "order_status": "Pago",
                "external_reference": external_ref,
                "instructions": f"Transação autorizada via token seguro ({payment_method}).",
            }

        if payment_method == "Boleto":
            external_ref = f"BOL-{order_id}-{timestamp_tag}-{unique_suffix}"
            return {
                "transaction_status": "Aguardando",
                "order_status": "Pendente",
                "external_reference": external_ref,
                "instructions": "Boleto gerado. Aguardando compensação bancária (1 a 2 dias úteis).",
            }

        raise ValueError(f"Método de pagamento não suportado: {payment_method}")