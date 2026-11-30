from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required

from app import db
from app.models import Product, Category, User, ensure_default_categories
from app.services.ai_search_service import AISearchService
from app.services.recommendation_engine import RecommendationEngine
from app.services.review_service import ReviewService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    ensure_default_categories()

    search_query = request.args.get("q", "").strip()
    category_id = request.args.get("categoria", type=int)
    min_price = request.args.get("min_preco", type=float)
    max_price = request.args.get("max_preco", type=float)
    sort_by = request.args.get("ordenar", "recent")

    products = AISearchService.search_catalog(
        search_query=search_query,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
    )

    categories = Category.query.order_by(Category.name.asc()).all()
    selected_category = db.session.get(Category, category_id) if category_id else None

    buyer_id = current_user.id if current_user.is_authenticated else None
    recommended_products = RecommendationEngine.get_personalized_for_buyer(
        buyer_id=buyer_id, limit=4
    )

    active_sellers_count = User.query.filter_by(role="vendedor", is_active_account=True).count()

    return render_template(
        "main/index.html",
        products=products,
        categories=categories,
        selected_category=selected_category,
        search_query=search_query,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        recommended_products=recommended_products,
        active_sellers_count=active_sellers_count,
    )


@main_bp.route("/produto/<int:product_id>")
def product_detail(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        flash("Produto não encontrado ou indisponível no momento.", "warning")
        return redirect(url_for("main.index"))

    related_products = RecommendationEngine.get_related_products(product, limit=4)
    review_data = ReviewService.get_product_reviews(product.id)

    return render_template(
        "main/product_detail.html",
        product=product,
        related_products=related_products,
        review_data=review_data,
    )


@main_bp.route("/produto/<int:product_id>/avaliar", methods=["POST"])
@login_required
def add_product_review(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        flash("Produto não encontrado.", "danger")
        return redirect(url_for("main.index"))

    try:
        rating = request.form.get("rating", 5, type=int)
        comment = request.form.get("comment", "")
        ReviewService.add_review(
            product_id=product.id,
            user_name=current_user.name,
            rating=rating,
            comment=comment,
        )
        flash("Obrigado! Sua avaliação foi publicada e ajuda a fortalecer o comércio local.", "success")
    except ValueError as err:
        flash(str(err), "warning")

    return redirect(url_for("main.product_detail", product_id=product.id))