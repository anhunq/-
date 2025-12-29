# app/models/product.py

from datetime import datetime
from app import db

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.DECIMAL(10, 2), nullable=False)
    discount = db.Column(db.DECIMAL(5, 2), nullable=True)  # 商品折扣（百分比）
    stock = db.Column(db.Integer, nullable=False)
    image = db.Column(db.String(255), nullable=True)
    category = db.Column(db.String(50), nullable=False, default='other')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    
    @property
    def image_url(self):
        """返回商品图片的URL"""
        if self.image and self.image.strip():
            # 检查是否是完整URL（以http://或https://开头）
            if self.image.startswith(('http://', 'https://')):
                return self.image
            # 否则当作文件名处理
            return f'/static/images/{self.image}'
        else:
            # 如果没有图片，返回默认图片
            return '/static/images/default.svg'
    
    @property
    def discounted_price(self):
        """计算折扣后的价格"""
        if self.discount and self.discount > 0:
            return self.price * (100 - self.discount) / 100
        return self.price
    
    @property
    def is_discounted(self):
        """检查商品是否有折扣"""
        return self.discount is not None and self.discount > 0
    
    # 关系
    cart_items = db.relationship('Cart', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    favorited_by = db.relationship('Favorite', back_populates='product', lazy=True)
    
    def __repr__(self):
        return f"<Product {self.name} (${self.price})>"
