import os
import yaml

class Config:
    def __init__(self):
        # 读取config.yaml配置文件
        with open('config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        mysql_config = config['mysql']
        flask_config = config['flask']
        session_config = config['session']
        
        # 数据库连接URI（MySQL格式）
        # 格式：mysql+pymysql://用户名:密码@主机:端口/数据库名
        self.SQLALCHEMY_DATABASE_URI = os.getenv(
            "DATABASE_URI", 
            f"mysql+pymysql://{mysql_config['username']}:{mysql_config['password']}@{mysql_config['host']}:{mysql_config['port']}/{mysql_config['database']}"
        )
        self.SQLALCHEMY_TRACK_MODIFICATIONS = False  # 关闭SQLAlchemy的修改跟踪（提高性能）
        self.SQLALCHEMY_ECHO = True  # 开发环境下打印SQL语句（生产环境关闭）
        self.SECRET_KEY = os.getenv("SECRET_KEY", flask_config['secret_key'])  # 用于JWT等加密
        self.DEBUG = flask_config.get('debug', True)


        self.DEBUG = flask_config.get('debug', True)

        # 添加 Session 配置
        self.SESSION_TYPE = session_config.get('type', 'filesystem')  # 默认使用文件系统
        self.SESSION_PERMANENT = session_config.get('permanent', True)
        self.SESSION_USE_SIGNER = session_config.get('use_signer', True)
        self.PERMANENT_SESSION_LIFETIME = session_config.get('lifetime', 3600 * 24 * 7)  # 默认7天