from flask import Blueprint, jsonify,send_file
import io
community_bp = Blueprint('community', __name__)

@community_bp.route('/images', methods=['GET'])
def get_community_list():
    """社区列表接口
    查询参数: page(默认1), per_page(默认20), sort(默认'latest')
    """
    from model import Image, Title, ImageTitle
    from sqlalchemy.orm import joinedload
    images = Image.query.filter_by(is_template=1) \
        .options(joinedload(Image.titles)).all()
    image_list = []
    for image in images:
        # 此时 image.titles 已经预加载，不会产生额外查询
        titles = [title.title_cn for title in image.titles]
        image_data = {
            'id': image.id,
            'user_id': image.user_id,
            'filename': image.filename,
            'image_structure': image.image_structure,
            'image_prompt': image.image_prompt,
            'is_template': image.is_template,
            'titles': titles,
            'file_size': len(image.image_info) if image.image_info else 0,
            'image_url': f'/api/image_gen/image/{image.id}/view'  # 添加图片访问URL
        }
        image_list.append(image_data)
    return jsonify(image_list)
