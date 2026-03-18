from flask import Blueprint, jsonify, request,session
from midderware import login_required
user_bp = Blueprint('user', __name__)

@user_bp.route('/login', methods=['POST'])
def login():
    from model import User  # 导入你的模型
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    # 参数检查
    if not username or not password:
        return jsonify({'status': 'error', 'message': '用户名和密码不能为空'}), 400
    try:
        # 直接查询匹配的用户记录
        user = User.query.filter(User.username == username, User.password == password).first()
        # 如果用户不存在
        if not user:
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401

        if user:
            # 用户存在，将信息存入Session
            session['user_id'] = user.id
            session['username'] = user.username
            session['logged_in'] = True

            return jsonify({
                'status': 'success',
                'message': '登录成功',
                'user': {'id': user.id, 'username': user.username}
            })
        else:
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@user_bp.route('/logout', methods=['POST'])
def logout():
    """用户注销接口"""
    session.clear()
    return jsonify({'status': 'success', 'message': '注销成功'})

@user_bp.route('/all_user', methods=['POST'])
def all_user():
    from model import User  # 导入你的模型
    # 查询数据
    posts = User.query.all()
    return jsonify([post.to_dict() for post in posts])


@user_bp.route('/posts', methods=['POST'])
def create_post():
    from extensions import db  # 从主应用模块导入 db
    from model import User  # 导入你的模型
    data = request.json

    username = data.get('username')
    password = data.get('password')
    # 参数检查
    if not username or not password:
        return jsonify({'status': 'error', 'message': '用户名和密码不能为空'}), 400
    # 创建新记录
    new_post = User(
        username=data.get('username'),
        password=data.get('password'),
    )

    # 使用 db.session
    db.session.add(new_post)
    db.session.commit()

    try:
        # 直接查询匹配的用户记录
        user = User.query.filter(User.username == username, User.password == password).first()
        # 如果用户不存在
        if not user:
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401

        if user:
            # 用户存在，将信息存入Session
            session['user_id'] = user.id
            session['username'] = user.username
            session['logged_in'] = True

            return jsonify({
                'status': 'success',
                'message': '登录成功',
                'user': {'id': user.id, 'username': user.username}
            })
        else:
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@user_bp.route('/whoisme', methods=['GET'])
@login_required
def whoisme():
    return jsonify({
        'status': 'success',
        'I`m':session['username'],
    })


@user_bp.route('/test-session', methods=['GET'])
def test_session():
    """测试session是否正常工作"""
    from flask import current_app

    try:
        # 1. 测试写入
        import time
        test_value = f"test_{time.time()}"
        session['test_key'] = test_value

        # 2. 立即读取
        read_value = session.get('test_key')

        # 3. 返回结果
        return jsonify({
            'status': 'success' if read_value == test_value else 'error',
            'test_written': test_value,
            'test_read': read_value,
            'match': read_value == test_value,
            'secret_key_exists': bool(current_app.config.get('SECRET_KEY')),
            'secret_key_length': len(current_app.config.get('SECRET_KEY', '')),
            'session_keys': list(session.keys())
        })
    except Exception as e:
        import traceback
        return jsonify({
            'status': 'error',
            'message': str(e),
            'traceback': traceback.format_exc()
        })

@user_bp.route('/test-all-title', methods=['GET'])
def test_all_title():
    """测试session是否正常工作"""
    from model import Title
    titles=Title.query.all()
    return jsonify([title.to_dict() for title in titles])
