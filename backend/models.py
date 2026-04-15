from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Memory(db.Model):
    __tablename__ = "memories"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=True)  # 新增title字段（兼容原有逻辑）
    content = db.Column(db.Text, nullable=True)       # 允许仅文字（nullable=True）
    category = db.Column(db.String(100), nullable=False, default="default")
    file_url = db.Column(db.String(500))              # 存储任意文件路径
    file_type = db.Column(db.String(50))              # 标记文件类型（image/video/other）
    is_deleted = db.Column(db.Boolean, default=False) # 软删除字段（兼容路由逻辑）
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,  # 新增返回title
            "content": self.content,
            "category": self.category,
            "file_url": f"/{self.file_url}" if self.file_url else "",
            "file_type": self.file_type,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S"),
            "is_deleted": self.is_deleted  # 兼容软删除逻辑
        }