from flask import Blueprint, jsonify, request
from app import db
from app.models import Product, Category
from app.services.ai_search_service import AISearchService

api_bp = Blueprint("api", __name__)


@api_bp.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "online",
        "service": "Flask Marketplace API v1",
        "lgpd_compliant": True,
    })


@api_bp.route("/categories", methods=["GET"])
def api_categories():
    categories = Category.query.order_by(Category.name.asc()).all()
    return jsonify({
        "count": len(categories),
        "categories": [c.to_dict() for c in categories],
    })


@api_bp.route("/products", methods=["GET"])
def api_products():
    q = request.args.get("q", "")
    category_id = request.args.get("category_id", type=int)

    products = AISearchService.search_catalog(search_query=q, category_id=category_id)
    return jsonify({
        "count": len(products),
        "products": [p.to_dict() for p in products],
    })


@api_bp.route("/products/<int:product_id>", methods=["GET"])
def api_product_detail(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        return jsonify({"error": "Produto não encontrado"}), 404
    return jsonify(product.to_dict())