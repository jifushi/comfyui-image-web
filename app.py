from flask import Flask
from config import Config
from extensions import db
from extensions import migrate
from flask_cors import CORS

# 导入模型
import model

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config())
    # # 初始化 CORS（放在最前面）
    CORS(app,
         origins=['http://localhost:8080', 'http://127.0.0.1:8080'],  # 允许的前端地址
         supports_credentials=True,  # 允许携带 cookie
         allow_headers=['Content-Type', 'Authorization'],  # 允许的请求头
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])  # 允许的方法
    # 初始化数据库
    db.init_app(app)
    
    # 初始化迁移管理器
    migrate.init_app(app, db)

    # 导入蓝图
    from blueprints.community import community_bp
    from blueprints.image_gen import image_gen_bp
    from blueprints.repository import repository_bp
    from blueprints.user import user_bp
    from blueprints.search import search_bp
    # 注册蓝图
    app.register_blueprint(community_bp,url_prefix='/api/community')
    app.register_blueprint(image_gen_bp, url_prefix='/api/image_gen')
    app.register_blueprint(repository_bp, url_prefix='/api/repository')
    app.register_blueprint(user_bp,url_prefix='/api/user')
    app.register_blueprint(search_bp,url_prefix='/api/search')
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)

    # 生成迁移数据库文件
    # flask db migrate
    # 使用迁移文件进行迁移
    # flask db upgrade