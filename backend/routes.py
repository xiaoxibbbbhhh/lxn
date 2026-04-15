from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models import db, Memory
from utils import resp_success, resp_error, paginate_data
from werkzeug.utils import secure_filename
import logging
import os
import uuid  # 新增：生成唯一文件名防覆盖

# 配置日志
logger = logging.getLogger(__name__)

# 创建蓝图（模块化路由）
memory_bp = Blueprint("memory", __name__, url_prefix="/api/memories")

UPLOAD_FOLDER = "static/uploads"  # 统一上传目录
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# 新增：判断文件类型
def get_file_type(filename):
    ext = filename.lower().split('.')[-1] if '.' in filename else ''
    if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'tiff']:
        return 'image'
    elif ext in ['mp4', 'webm', 'ogg', 'mov', 'avi', 'mkv', 'flv']:
        return 'video'
    elif ext in ['txt', 'doc', 'docx', 'pdf', 'zip', 'rar', 'mp3', 'wav']:
        return 'other'
    else:
        return 'unknown'


# 1. 创建回忆（支持任意文件上传+仅文字）
@memory_bp.route("", methods=["POST"])
def create_memory():
    try:
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        category = request.form.get("category", "default").strip()
        file = request.files.get("file")  # 改名为file，支持任意文件

        # 仅要求标题/内容至少一个存在（允许仅文字/仅文件）
        if not title and not content and not file:
            return resp_error("标题、内容、文件至少填写/上传一项", 400)

        file_url = None
        file_type = None
        if file and file.filename:  # 有文件才处理
            # 生成唯一文件名防覆盖
            original_filename = secure_filename(file.filename)
            ext = original_filename.split('.')[-1] if '.' in original_filename else ''
            unique_filename = f"{uuid.uuid4().hex}.{ext}" if ext else f"{uuid.uuid4().hex}"
            save_path = os.path.join(UPLOAD_FOLDER, unique_filename)

            # 保存任意文件
            file.save(save_path)
            file_url = save_path
            file_type = get_file_type(original_filename)

        memory = Memory(
            title=title,
            content=content,
            category=category,
            file_url=file_url,
            file_type=file_type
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


# 4. 更新回忆（支持仅文字修改）
@memory_bp.route("/<int:memory_id>", methods=["PUT"])
def update_memory(memory_id):
    try:
        memory = Memory.query.filter_by(id=memory_id, is_deleted=False).first()
        if not memory:
            return resp_error("回忆不存在或已删除", 404)

        data = request.get_json()
        if "title" in data:
            title = data["title"].strip()
            memory.title = title  # 允许清空title（仅文字场景）

        if "content" in data:
            content = data["content"].strip()
            memory.content = content  # 允许清空content（仅文件场景）

        if "category" in data:
            memory.category = data["category"].strip()

        # 不强制标题/内容必填（支持仅文件的场景修改）
        db.session.commit()
        return resp_success(memory.to_dict(), "更新成功")
    except Exception as e:
        db.session.rollback()
        return resp_error("服务器错误", 500)


# 5. 删除回忆（软删除+物理删除文件）
@memory_bp.route("/<int:memory_id>", methods=["DELETE"])
def delete_memory(memory_id):
    try:
        memory = Memory.query.filter_by(id=memory_id, is_deleted=False).first()
        if not memory:
            return resp_error("回忆不存在或已删除", 404)

        # 物理删除文件（如果存在）
        if memory.file_url and os.path.exists(memory.file_url):
            try:
                os.remove(memory.file_url)
                logger.info(f"删除文件成功：{memory.file_url}")
            except Exception as e:
                logger.error(f"删除文件失败：{str(e)}")

        memory.is_deleted = True
        db.session.commit()
        return resp_success(msg="删除成功")
    except Exception as e:
        db.session.rollback()
        return resp_error("删除失败", 500)