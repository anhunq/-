# app/models/logistics.py

from datetime import datetime
from app import db

class Logistics(db.Model):
    __tablename__ = 'logistics'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), unique=True, nullable=False)
    courier = db.Column(db.String(50), nullable=False)  # 快递公司
    tracking_number = db.Column(db.String(100), nullable=False)  # 快递单号
    shipping_time = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)  # 发货时间
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)  # 更新时间
    
    # 关系
    order = db.relationship('Order', backref=db.backref('logistics', uselist=False), lazy=True)
    
    def __repr__(self):
        return f"<Logistics {self.id} (Order:{self.order_id}, Courier:{self.courier}, Tracking:{self.tracking_number})>"
