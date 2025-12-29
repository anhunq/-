# app/models/favorite.py

from datetime import datetime
from app import db

class Favorite(db.Model):
    __tablename__ = 'favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 用户ID
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)  # 商品ID
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)  # 收藏时间
    
    # 唯一约束：一个用户只能收藏一次同一商品
    __table_args__ = (db.UniqueConstraint('user_id', 'product_id', name='_user_product_uc'),)
    
    # 关系
    user = db.relationship('User', back_populates='favorites')
    product = db.relationship('Product', back_populates='favorited_by')
    
    def __repr__(self):
        return f"<Favorite User:{self.user_id} Product:{self.product_id}>"
