# app/routes/coupon.py

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Coupon, UserCoupon

# 创建蓝图
coupon_bp = Blueprint('coupon', __name__)

@coupon_bp.route('/coupons')
def list_coupons():
    """列出所有可用的优惠券"""
    current_time = datetime.utcnow()
    coupons = Coupon.query.filter(
        Coupon.is_active == True,
        Coupon.start_date <= current_time,
        Coupon.end_date >= current_time
    ).all()
    return render_template('coupons.html', coupons=coupons)

@coupon_bp.route('/coupon/claim/<int:coupon_id>')
@login_required
def claim_coupon(coupon_id):
    """领取优惠券"""
    # 检查优惠券是否存在且有效
    current_time = datetime.utcnow()
    coupon = Coupon.query.filter(
        Coupon.id == coupon_id,
        Coupon.is_active == True,
        Coupon.start_date <= current_time,
        Coupon.end_date >= current_time
    ).first()
    
    if not coupon:
        flash('该优惠券不存在或已过期', 'danger')
        return redirect(url_for('main.promotions'))
    
    # 检查用户是否已经领取过该优惠券
    existing_coupon = UserCoupon.query.filter(
        UserCoupon.user_id == current_user.id,
        UserCoupon.coupon_id == coupon_id
    ).first()
    
    if existing_coupon:
        flash('您已经领取过该优惠券了', 'warning')
        return redirect(url_for('main.promotions'))
    
    # 领取优惠券
    user_coupon = UserCoupon(
        user_id=current_user.id,
        coupon_id=coupon_id
    )
    
    db.session.add(user_coupon)
    db.session.commit()
    
    flash(f'成功领取{coupon.name}优惠券！', 'success')
    return redirect(url_for('main.promotions'))


@coupon_bp.route('/user/coupons')
@login_required
def user_coupons():
    """查看用户已领取的优惠券"""
    current_time = datetime.utcnow()
    
    # 已领取的优惠券，包括已使用和未使用的
    user_coupons = UserCoupon.query.join(Coupon).filter(
        UserCoupon.user_id == current_user.id
    ).order_by(UserCoupon.created_at.desc()).all()
    
    return render_template('coupon/user_coupons.html', user_coupons=user_coupons, current_time=current_time)
