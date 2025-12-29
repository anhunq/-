# app/models/order.py

from datetime import datetime
from app import db

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    address_id = db.Column(db.Integer, db.ForeignKey('addresses.id'), nullable=False)  # 收货地址ID
    total = db.Column(db.DECIMAL(10, 2), nullable=False)
    status = db.Column(db.Enum('pending', 'shipped', 'completed', 'cancelled'), default='pending', nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)  # 添加支付方式字段
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    # 关系
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    address = db.relationship('Address', backref='orders', lazy=True)
    
    def __repr__(self):
        return f"<Order {self.id} (User:{self.user_id}) Status:{self.status} Payment:{self.payment_method}>"


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.DECIMAL(10, 2), nullable=False)
    
    def __repr__(self):
        return f"<OrderItem {self.id} (Order:{self.order_id} Product:{self.product_id} Quantity:{self.quantity})>"
