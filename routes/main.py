# app/routes/main.py

from flask import Blueprint, render_template, make_response
from app.models import Product

# 创建蓝图
main = Blueprint('main', __name__)

@main.route('/')
def index():
    """网站首页"""
    # 获取最新的8个商品展示在首页
    products = Product.query.order_by(Product.created_at.desc()).limit(8).all()
    return render_template('index.html', products=products)

@main.route('/categories')
def categories():
    """商品分类页面"""
    return render_template('categories.html', title='商品分类')

from datetime import datetime
from app.models import Coupon

@main.route('/promotions')
def promotions():
    """优惠活动页面"""
    current_time = datetime.utcnow()
    coupons = Coupon.query.filter(
        Coupon.is_active == True,
        Coupon.start_date <= current_time,
        Coupon.end_date >= current_time
    ).all()
    
    # 获取有折扣的商品（折扣>0）
    discounted_products = Product.query.filter(Product.discount > 0).all()
    
    return render_template('promotions.html', title='优惠活动', coupons=coupons, discounted_products=discounted_products)

@main.route('/simple-test')
def simple_test():
    """简单图片测试页面"""
    return render_template('simple_test.html')

@main.route('/customer-service')
def customer_service():
    """客户服务页面"""
    return render_template('customer_service.html', title='客户服务')
