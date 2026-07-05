from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from backend.hiremind.extensions import db
from backend.hiremind.models import BlogLike, BlogPost, User

blog_bp = Blueprint("blog", __name__, url_prefix="/api/blog")


@blog_bp.get("")
def list_posts():
    category = request.args.get("category")
    query = BlogPost.query.order_by(BlogPost.created_at.desc())
    if category and category != "All":
        query = query.filter_by(category=category)
    posts = query.all()
    user_id = None
    try:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
        user_id = int(uid) if uid else None
    except Exception:
        pass
    return jsonify({"posts": [p.to_dict(user_id) for p in posts]})


@blog_bp.post("")
@jwt_required()
def create_post():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    category = (data.get("category") or "").strip()
    content = (data.get("content") or data.get("description") or "").strip()

    if not title or not category or not content:
        return jsonify({"error": "Title, category, and content are required"}), 400

    post = BlogPost(
        author_id=user.id,
        title=title,
        category=category,
        content=content,
        excerpt=content[:200] + "..." if len(content) > 200 else content,
    )
    db.session.add(post)
    db.session.commit()
    return jsonify({"message": "Blog published", "post": post.to_dict()}), 201


@blog_bp.post("/<int:post_id>/like")
@jwt_required()
def like_post(post_id):
    user = User.query.get(int(get_jwt_identity()))
    post = BlogPost.query.get_or_404(post_id)
    existing = BlogLike.query.filter_by(post_id=post_id, user_id=user.id).first()
    if existing:
        db.session.delete(existing)
        post.likes_count = max(0, post.likes_count - 1)
        liked = False
    else:
        db.session.add(BlogLike(post_id=post_id, user_id=user.id))
        post.likes_count += 1
        liked = True
    db.session.commit()
    return jsonify({"likes_count": post.likes_count, "liked": liked})
