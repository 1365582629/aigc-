# models/detection_result.py
from datetime import datetime
from models.database import db
from sqlalchemy import ForeignKey

class DetectionResult(db.Model):
    __tablename__ = "detection_results"
    detection_result_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment="检测结果唯一标识")
    content_id = db.Column(db.BigInteger, ForeignKey("contents.content_id"), nullable=False, comment="所属内容ID")
    is_aigc = db.Column(db.CHAR(1), default="0", nullable=False, comment="是否AI生成")
    confidence_score = db.Column(db.DECIMAL(5, 2), comment="置信度得分")
    detection_method = db.Column(db.String(50), default="", comment="使用的检测方法")
    detection_time = db.Column(db.DateTime, default=datetime.utcnow, comment="检测时间")
    create_by = db.Column(db.String(64), default="", comment="创建者")
    create_time = db.Column(db.DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = db.Column(db.String(64), default="", comment="更新者")
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    remark = db.Column(db.String(500), comment="备注")
    is_valid = db.Column(db.CHAR(1), default="1", comment="是否有效")