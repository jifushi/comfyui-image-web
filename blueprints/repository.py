from flask import Blueprint, jsonify, request, session, send_file
from midderware import login_required
repository_bp = Blueprint('repository', __name__)

#将当前用户的所有图片都展示在仓库中
@repository_bp.route('/images', methods=['GET'])
@login_required
def get_user_repositories():
    """个人仓库列表接口
    查询参数: page(默认1), per_page(默认20)
    """
    from model import Image,Title,ImageTitle
    from sqlalchemy.orm import joinedload

    images = Image.query.filter_by(user_id=session["user_id"]) \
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
            # 建议使用 url_for 动态生成
            'image_url': f'/api/image_gen/image/{image.id}/view'
        }
        image_list.append(image_data)

    # images=Image.query.filter(Image.user_id == session["user_id"])
    # image_list = []
    # for image in images:
    #     image_and_titles = ImageTitle.query.filter_by(image_id=image.image_id).all()
    #     titles=[]
    #     for image_and_title in image_and_titles:
    #         title=Title.query.filter_by(id=image_and_title.title_id).first()
    #         titles.append(title.title_cn)
    #     image_data = {
    #         'id': image.id,
    #         'user_id': image.user_id,
    #         'filename': image.filename,
    #         'image_structure' : image.image_structure,
    #         'image_prompt' : image.image_prompt,
    #         'is_template': image.is_template,
    #         'titles' : titles,
    #         'file_size': len(image.image_info) if image.image_info else 0,
    #         'image_url': f'127.0.0.1:5000/api/image_gen/image/{image.id}/view'  # 添加图片访问URL
    #     }
    #     image_list.append(image_data)
    return jsonify(image_list)
