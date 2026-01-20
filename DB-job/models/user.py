# models/user.py
from models.database import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import relationship

class User(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.BigInteger, primary_key=True, nullable=False, autoincrement=True, comment="用户ID")
    user_name = db.Column(db.String(64), nullable=False, comment="用户名")
    password = db.Column(db.String(1024), comment="密码")
    
    uploads = relationship("Upload", backref="user", lazy=True)
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
