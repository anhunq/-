# app/models/address.py

from datetime import datetime
from app import db

class Address(db.Model):
    __tablename__ = 'addresses'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_name = db.Column(db.String(50), nullable=False, comment='收件人')
    phone = db.Column(db.String(20), nullable=False, comment='手机号码')
    province = db.Column(db.String(50), nullable=False, comment='省份')
    city = db.Column(db.String(50), nullable=False, comment='城市')
    district = db.Column(db.String(50), nullable=False, comment='区/县')
    detail_address = db.Column(db.String(200), nullable=False, comment='详细地址')
    is_default = db.Column(db.Boolean, default=False, nullable=False)  # 是否默认地址
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # 关系 - 不需要在这里定义完整关系，User模型中已经定义了
    
    def __repr__(self):
        return f"<Address {self.id} (User:{self.user_id}) Recipient:{self.recipient_name}>"
