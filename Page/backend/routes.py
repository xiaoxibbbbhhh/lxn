from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models import db, Memory
from utils import resp_success, resp_error, paginate_data
from werkzeug.utils import secure_filename
import logging
import os

# 配置日志
logger = logging.getLogger(__name__)

# 创建蓝图（模块化路由）
memory_bp = Blueprint("memory", __name__, url_prefix="/api/memories")

UPLOAD_FOLDER = "static"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 1. 创建回忆（支持图片上传）
@memory_bp.route("", methods=["POST"])
def create_memory():
    try:
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category = request.form.get("category", "default").strip()
        image = request.files.get("image")

        if not title:
            return resp_error("标题不能为空或仅含空白字符", 400)
        if not content:
            return resp_error("内容不能为空或仅含空白字符", 400)

        image_url = None
        if image:
            filename = secure_filename(image.filename)
            save_path = os.path.join(UPLOAD_FOLDER, filename)
            image.save(save_path)
            image_url = save_path

        memory = Memory(
            title=title,
            content=content,
            category=category,
            image_url=image_url
        )
        db.session.add(memory)
        db.session.commit()
        logger.info(f"创建回忆成功，ID：{memory.id}")
        return resp_success(memory.to_dict(), "创建回忆成功")

    except IntegrityError as e:
        db.session.rollback()
        return resp_error("数据格式错误", 400)
    except Exception as e:
        db.session.rollback()
        logger.error(f"错误：{str(e)}")
        return resp_error("服务器内部错误", 500)


# 2. 获取回忆列表（支持分页、分类筛选）
@memory_bp.route("", methods=["GET"])
def get_memory_list():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        category = request.args.get("category")

        query = Memory.query.filter_by(is_deleted=False)
        if category and category.strip():
            query = query.filter_by(category=category.strip())

        query = query.order_by(Memory.create_time.desc())
        paginated_data = paginate_data(query, page, per_page)
        return resp_success(paginated_data, "获取列表成功")

    except Exception as e:
        return resp_error("获取列表失败", 500)


# 3. 获取单个回忆详情
@memory_bp.route("/<int:memory_id>", methods=["GET"])
def get_memory_detail(memory_id):
    try:
        memory = Memory.query.filter_by(id=memory_id, is_deleted=False).first()
        if not memory:
            return resp_error("回忆不存在或已删除", 404)
        return resp_success(memory.to_dict(), "获取详情成功")
    except Exception as e:
        return resp_error("获取详情失败", 500)


# 4. 更新回忆
@memory_bp.route("/<int:memory_id>", methods=["PUT"])
def update_memory(memory_id):
    try:
        memory = Memory.query.filter_by(id=memory_id, is_deleted=False).first()
        if not memory:
            return resp_error("回忆不存在或已删除", 404)

        data = request.get_json()
        if "title" in data:
            title = data["title"].strip()
            if not title:
                return resp_error("标题不能为空", 400)
            memory.title = title

        if "content" in data:
            content = data["content"].strip()
            if not content:
                return resp_error("内容不能为空", 400)
            memory.content = content

        if "category" in data:
            memory.category = data["category"].strip()

        db.session.commit()
        return resp_success(memory.to_dict(), "更新成功")
    except Exception as e:
        db.session.rollback()
        return resp_error("服务器错误", 500)


# 5. 删除回忆（软删除）
@memory_bp.route("/<int:memory_id>", methods=["DELETE"])
def delete_memory(memory_id):
    try:
        memory = Memory.query.filter_by(id=memory_id, is_deleted=False).first()
        if not memory:
            return resp_error("回忆不存在或已删除", 404)

        memory.is_deleted = True
        db.session.commit()
        return resp_success(msg="删除成功")
    except Exception as e:
        db.session.rollback()
        return resp_error("删除失败", 500)