from flask import jsonify
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# 通用响应格式
def resp_success(data=None, msg="操作成功"):
    """
    成功响应封装
    :param data: 响应数据
    :param msg: 提示信息
    :return: JSON响应
    """
    return jsonify({
        "code": 200,
        "msg": msg,
        "data": data
    })


def resp_error(msg="操作失败", code=400):
    """
    失败响应封装
    :param msg: 错误信息
    :param code: 错误码
    :return: JSON响应
    """
    logger.error(f"错误响应 - 码：{code}，信息：{msg}")
    return jsonify({
        "code": code,
        "msg": msg,
        "data": None
    })


# 分页处理工具
def paginate_data(query, page, per_page):
    """
    分页处理工具
    :param query: SQLAlchemy查询对象
    :param page: 页码（最小1）
    :param per_page: 每页条数（1-100）
    :return: 分页数据字典
    """
    # 边界值处理
    page = max(1, page)
    per_page = max(1, min(100, per_page))  # 限制每页最多100条

    try:
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        return {
            "items": [item.to_dict() for item in paginated.items],
            "total": paginated.total,
            "page": page,
            "per_page": per_page,
            "pages": paginated.pages,
            "has_next": paginated.has_next,
            "has_prev": paginated.has_prev
        }
    except Exception as e:
        logger.error(f"分页处理失败：{str(e)}")
        raise