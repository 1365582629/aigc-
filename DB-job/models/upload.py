# models/upload.py
from datetime import datetime
from models.database import db
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey

class Upload(db.Model):
    __tablename__ = "uploads"
    upload_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment="上传记录唯一标识")
    user_id = db.Column(db.BigInteger, ForeignKey('users.user_id'), nullable=False, comment="上传用户ID")
    upload_time = db.Column(db.DateTime, default=datetime.utcnow, comment="上传时间")
    status = db.Column(db.String(20), default="Pending", comment="状态（Pending、Processing、Completed等）")
    batch_id = db.Column(db.BigInteger, comment="批次ID（如果需要）")
    create_by = db.Column(db.String(64), default="", comment="创建者")
    create_time = db.Column(db.DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = db.Column(db.String(64), default="", comment="更新者")
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    remark = db.Column(db.String(500), comment="备注")
    is_valid = db.Column(db.CHAR(1), default="1", comment="是否有效（1有效，0无效）")
    md5 = db.Column(db.String(32), nullable=False, comment="文件MD5值")