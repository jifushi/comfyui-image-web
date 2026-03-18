from datetime import datetime
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from extensions import db
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password = db.Column(db.String(128))
    images = db.relationship(
        'Image',
        backref='author',
        lazy='dynamic',
        cascade='all, delete'  # 删除用户时，级联删除其所有图像
    )

    def to_dict(self):
        """将用户对象转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'password': self.password,
        }
    
class Image(db.Model):
    __tablename__ = 'image'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id',ondelete='CASCADE'), nullable=False)
    filename = db.Column(db.String(128), nullable=False) #文件名称，后续修改为图片名称
    image_structure = db.Column(db.Text, nullable=True) #图像的结构表述
    image_prompt = db.Column(db.Text, nullable=True) #图像的提示词
    image_info = db.Column(MEDIUMBLOB, nullable=False) #用于存储图像的二进制文件
    is_template = db.Column(db.Boolean, default=False) #用于判断当前的图片是否为模板

    # details = db.relationship(
    #     'ImageDetails',
    #     backref='image',
    #     uselist=False,
    #     cascade='all, delete',
    #     passive_deletes=True
    # )
    titles = db.relationship(
        'Title',
        secondary='image_title',
        backref=db.backref('images', lazy='dynamic'),
        cascade='all, delete',
        passive_deletes=True
    )
    def to_dict(self):
        """将用户对象转换为字典"""
        return {
            'user_id': self.user_id,
            'filename': self.filename,
            'image_info': len(self.image_info) if self.image_info else 0,
            'is_template': self.is_template,
        }

class Title(db.Model):
    __tablename__ = 'title'
    id = db.Column(db.Integer, primary_key=True)
    title_cn = db.Column(db.String(128), nullable=False)
    title_en = db.Column(db.String(128), nullable=False)
    def to_dict(self):
        """将用户对象转换为字典"""
        return {
            'title_cn': self.title_cn,
            'title_en': self.title_en,
        }

class ImageTitle(db.Model):
    __tablename__ = 'image_title'
    id = db.Column(db.Integer, primary_key=True)
    image_id = db.Column(db.Integer, db.ForeignKey('image.id',ondelete='CASCADE'), nullable=False)
    title_id = db.Column(db.Integer, db.ForeignKey('title.id',ondelete='CASCADE'), nullable=False)
    def to_dict(self):
        """将用户对象转换为字典"""
        return {
            'image_id': self.image_id,
            'title_id': self.title_id,
        }