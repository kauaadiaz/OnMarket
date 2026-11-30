from datetime import datetime, timezone

_IN_MEMORY_REVIEWS: dict[int, list[dict]] = {}


class ReviewService:
    @staticmethod
    def add_review(product_id: int, user_name: str, rating: int, comment: str) -> dict:
        rating_int = max(1, min(5, int(rating)))
        clean_comment = (comment or "").strip()
        if not clean_comment:
            raise ValueError("O comentário da avaliação não pode estar vazio.")

        review_entry = {
            "product_id": product_id,
            "user_name": user_name,
            "rating": rating_int,
            "comment": clean_comment,
            "created_at": datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M"),
        }
        _IN_MEMORY_REVIEWS.setdefault(product_id, []).insert(0, review_entry)
        return review_entry

    @staticmethod
    def get_product_reviews(product_id: int) -> dict:
        reviews = _IN_MEMORY_REVIEWS.get(product_id, [])
        if not reviews:
            return {"reviews": [], "average": 5.0, "count": 0}
        avg = round(sum(r["rating"] for r in reviews) / len(reviews), 1)
        return {"reviews": reviews, "average": avg, "count": len(reviews)}