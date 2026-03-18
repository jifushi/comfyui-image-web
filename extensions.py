# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# 创建全局扩展实例
db = SQLAlchemy()
migrate = Migrate()

# 可以在这里添加其他扩展