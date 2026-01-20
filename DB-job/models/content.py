# models/content.py
from datetime import datetime
from models.database import db
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class Content(db.Model):
    __tablename__ = "contents"
    content_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment="内容唯一标识")
    upload_id = db.Column(db.BigInteger, ForeignKey("uploads.upload_id"), nullable=False, comment="所属上传记录ID")
    parent_content_id = db.Column(db.BigInteger, ForeignKey("contents.content_id"), comment="父内容ID")
    content_type = db.Column(db.String(20), nullable=False, comment="内容类型（Text、Voice、Image、Video等）")
    data = db.Column(db.Text, nullable=False, comment="内容数据（文本或URL）")
    status = db.Column(db.String(20), default="Pending", comment="状态")
    meta_data = db.Column("metadata", db.JSON, comment="元数据")
    error_messages = db.Column(db.Text, comment="错误信息")
    create_by = db.Column(db.String(64), default="", comment="创建者")
    create_time = db.Column(db.DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = db.Column(db.String(64), default="", comment="更新者")
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    remark = db.Column(db.String(500), comment="备注")
    is_valid = db.Column(db.CHAR(1), default="1", comment="是否有效（1有效，0无效）")
    
    detection_results = relationship("DetectionResult", backref="content", lazy=True)