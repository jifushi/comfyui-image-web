from math import ceil

from flask import Blueprint, jsonify, request

search_bp = Blueprint('search', __name__)

@search_bp.route('/tags', methods=['GET'])
def search_by_tag():
    """标签搜索接口
    查询参数: 
        type: 搜索范围(community/repository, 必传)
        tag: 标签关键词(必传)
        page: 页码(默认1)
        per_page: 每页数量(默认20)
    """
    from model import ImageTitle
    search_type = request.args.get('type')
    tag = request.args.get('tag')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not search_type or not tag:
        return jsonify({'status': 'error', 'message': '缺少type或tag参数'}), 400

    # 1. 先查询总数（不包含分页）
    total_query = ImageTitle.query.filter_by(type=search_type, tag=tag)
    total_count = total_query.count()

    # 2. 计算总页数
    total_pages = ceil(total_count / per_page)

    # 3. 应用分页查询
    items = total_query.paginate(page=page, per_page=per_page).items

    # 4. 返回包含分页信息的响应
    return jsonify({
        'status': 'success',
        'data': [item.to_dict() for item in items],  # 序列化数据
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_count': total_count,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    })