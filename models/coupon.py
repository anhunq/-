# app/models/coupon.py

from datetime import datetime
from app import db

class Coupon(db.Model):
    __tablename__ = 'coupons'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # 优惠券名称
    description = db.Column(db.String(200), nullable=False)  # 优惠券描述
    discount_type = db.Column(db.Enum('amount', 'percentage'), default='amount', nullable=False)  # 折扣类型：金额/百分比
    discount_value = db.Column(db.DECIMAL(10, 2), nullable=False)  # 折扣值
    minimum_amount = db.Column(db.DECIMAL(10, 2), nullable=False, default=0)  # 最低使用金额
    maximum_discount = db.Column(db.DECIMAL(10, 2), nullable=True)  # 最大折扣金额（百分比类型时使用）
    start_date = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)  # 生效日期
    end_date = db.Column(db.TIMESTAMP, nullable=False)  # 失效日期
    is_active = db.Column(db.Boolean, default=True, nullable=False)  # 是否有效
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)  # 适用商品ID（如果为NULL则适用于所有商品）
    
    # 关系
    user_coupons = db.relationship('UserCoupon', backref='coupon', lazy=True)
    product = db.relationship('Product', backref='coupons', lazy=True)
    
    def __repr__(self):
        return f"<Coupon {self.name} ({self.discount_value}{'%' if self.discount_type == 'percentage' else '元'})>"

class UserCoupon(db.Model):
    __tablename__ = 'user_coupons'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # 用户ID
    coupon_id = db.Column(db.Integer, db.ForeignKey('coupons.id'), nullable=False)  # 优惠券ID
    is_used = db.Column(db.Boolean, default=False, nullable=False)  # 是否已使用
    used_at = db.Column(db.TIMESTAMP, nullable=True)  # 使用时间
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, nullable=False)  # 领取时间
    
    # 唯一约束：一个用户只能领取一次同一优惠券
    __table_args__ = (db.UniqueConstraint('user_id', 'coupon_id', name='_user_coupon_uc'),)
    
    def __repr__(self):
        return f"<UserCoupon User:{self.user_id} Coupon:{self.coupon_id} Used:{self.is_used}>"
