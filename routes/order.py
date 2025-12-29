# app/routes/order.py

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Order, OrderItem, Cart, Product, Coupon, UserCoupon, Address
from app.forms import OrderForm

# 创建蓝图
order = Blueprint('order', __name__)


@order.route('/order/create', methods=['GET', 'POST'])
@login_required
def create():
    """创建订单"""
    form = OrderForm()
    cart_items = Cart.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('购物车是空的，无法创建订单。', 'warning')
        return redirect(url_for('cart.index'))
    
    # 计算原始订单总额
    original_total = sum(item.product.price * item.quantity for item in cart_items)
    
    # 获取用户已领取但未使用的优惠券
    current_time = datetime.utcnow()
    available_coupons = UserCoupon.query.join(Coupon).filter(
        UserCoupon.user_id == current_user.id,
        UserCoupon.is_used == False,
        Coupon.is_active == True,
        Coupon.start_date <= current_time,
        Coupon.end_date >= current_time,
        Coupon.minimum_amount <= original_total  # 只显示满足最低消费金额的优惠券
    ).all()
    
    # 将优惠券添加到表单选项中
    form.coupon_id.choices = [(0, '不使用优惠券')] + [(uc.coupon_id, f'{uc.coupon.name} - {uc.coupon.description}') for uc in available_coupons]
    
    # 获取用户的地址列表
    user_addresses = Address.query.filter_by(user_id=current_user.id).all()
    if not user_addresses:
        flash('您还没有添加收货地址，请先添加地址。', 'warning')
        return redirect(url_for('user.add_address'))
    
    # 将地址添加到表单选项中
    form.address_id.choices = [(addr.id, f'{addr.recipient_name} {addr.phone} - {addr.province}{addr.city}{addr.district}{addr.detail_address}') for addr in user_addresses]
    
    # 添加支付方式选项
    form.payment_method.choices = [
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('credit_card', '信用卡'),
        ('bank_transfer', '银行转账')
    ]
    
    # 应用优惠券后的总金额
    discount = 0
    selected_coupon_id = form.coupon_id.data
    if selected_coupon_id and selected_coupon_id > 0:
        selected_coupon = UserCoupon.query.filter_by(coupon_id=selected_coupon_id, user_id=current_user.id).first()
        if selected_coupon and not selected_coupon.is_used:
            coupon = selected_coupon.coupon
            if coupon.discount_type == 'amount':
                discount = coupon.discount_value
            elif coupon.discount_type == 'percentage':
                discount = original_total * (coupon.discount_value / 100)
                # 应用最大折扣限制
                if coupon.maximum_discount:
                    discount = min(discount, coupon.maximum_discount)
    
    total = max(0, original_total - discount)
    
    if form.validate_on_submit():
        # 创建新订单
        new_order = Order(
            user_id=current_user.id, 
            total=total,
            address_id=form.address_id.data,
            payment_method=form.payment_method.data
        )
        db.session.add(new_order)
        db.session.flush()  # 获取订单ID
        
        # 添加订单详情
        for item in cart_items:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            )
            db.session.add(order_item)
            
            # 更新商品库存
            product = item.product
            product.stock -= item.quantity
        
        # 应用优惠券
        selected_coupon_id = form.coupon_id.data
        if selected_coupon_id and selected_coupon_id > 0:
            user_coupon = UserCoupon.query.filter_by(
                user_id=current_user.id,
                coupon_id=selected_coupon_id,
                is_used=False
            ).first()
            if user_coupon:
                user_coupon.is_used = True
                user_coupon.used_at = datetime.utcnow()
        
        # 清空购物车
        Cart.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        flash('订单创建成功！', 'success')
        return redirect(url_for('order.detail', order_id=new_order.id))
    
    return render_template('order/create.html', form=form, cart_items=cart_items, total=total, original_total=original_total, discount=discount)


@order.route('/orders')
@login_required
def list():
    """查看订单列表"""
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('order/list.html', orders=orders)


@order.route('/order/buy_now/<int:product_id>', methods=['GET', 'POST'])
@login_required
def buy_now(product_id):
    """立即购买功能"""
    form = OrderForm()
    product = Product.query.get_or_404(product_id)
    
    # 检查库存
    if product.stock <= 0:
        flash('该商品已售罄。', 'danger')
        return redirect(url_for('product.detail', product_id=product_id))
    
    # 获取购买数量
    quantity = int(request.form.get('quantity', 1))
    if quantity < 1 or quantity > product.stock:
        quantity = 1
    
    # 计算原始订单总额
    original_total = product.price * quantity
    
    # 获取用户已领取但未使用的优惠券
    current_time = datetime.utcnow()
    available_coupons = UserCoupon.query.join(Coupon).filter(
        UserCoupon.user_id == current_user.id,
        UserCoupon.is_used == False,
        Coupon.is_active == True,
        Coupon.start_date <= current_time,
        Coupon.end_date >= current_time,
        Coupon.minimum_amount <= original_total  # 只显示满足最低消费金额的优惠券
    ).all()
    
    # 将优惠券添加到表单选项中
    form.coupon_id.choices = [(0, '不使用优惠券')] + [(uc.coupon_id, f'{uc.coupon.name} - {uc.coupon.description}') for uc in available_coupons]
    
    # 获取用户的地址列表
    user_addresses = Address.query.filter_by(user_id=current_user.id).all()
    if not user_addresses:
        flash('您还没有添加收货地址，请先添加地址。', 'warning')
        return redirect(url_for('user.add_address'))
    
    # 将地址添加到表单选项中
    form.address_id.choices = [(addr.id, f'{addr.recipient_name} {addr.phone} - {addr.province}{addr.city}{addr.district}{addr.detail_address}') for addr in user_addresses]
    
    # 添加支付方式选项
    form.payment_method.choices = [
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('credit_card', '信用卡'),
        ('bank_transfer', '银行转账')
    ]
    
    # 应用优惠券后的总金额
    discount = 0
    selected_coupon_id = form.coupon_id.data
    if selected_coupon_id and selected_coupon_id > 0:
        selected_coupon = UserCoupon.query.filter_by(coupon_id=selected_coupon_id, user_id=current_user.id).first()
        if selected_coupon and not selected_coupon.is_used:
            coupon = selected_coupon.coupon
            if coupon.discount_type == 'amount':
                discount = coupon.discount_value
            elif coupon.discount_type == 'percentage':
                discount = original_total * (coupon.discount_value / 100)
                # 应用最大折扣限制
                if coupon.maximum_discount:
                    discount = min(discount, coupon.maximum_discount)
    
    total = max(0, original_total - discount)
    
    if form.validate_on_submit():
        # 创建新订单
        new_order = Order(
            user_id=current_user.id, 
            total=total,
            address_id=form.address_id.data,
            payment_method=form.payment_method.data
        )
        db.session.add(new_order)
        db.session.flush()  # 获取订单ID
        
        # 添加订单详情
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product_id,
            quantity=quantity,
            price=product.price
        )
        db.session.add(order_item)
        
        # 更新商品库存
        product.stock -= quantity
        
        # 应用优惠券
        selected_coupon_id = form.coupon_id.data
        if selected_coupon_id and selected_coupon_id > 0:
            user_coupon = UserCoupon.query.filter_by(
                user_id=current_user.id,
                coupon_id=selected_coupon_id,
                is_used=False
            ).first()
            if user_coupon:
                user_coupon.is_used = True
                user_coupon.used_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('订单创建成功！', 'success')
        return redirect(url_for('order.detail', order_id=new_order.id))
    
    # 创建一个虚拟的购物车项列表，用于复用模板
    virtual_cart_items = [{"product": product, "quantity": quantity}]
    return render_template('order/create.html', form=form, cart_items=virtual_cart_items, total=total, original_total=original_total, discount=discount)


@order.route('/order/<int:order_id>')
@login_required
def detail(order_id):
    """查看订单详情"""
    order = Order.query.get_or_404(order_id)
    
    # 检查是否是当前用户的订单
    if order.user_id != current_user.id and not current_user.is_admin():
        flash('您没有权限查看此订单。', 'danger')
        return redirect(url_for('order.list'))
    
    return render_template('order/detail.html', order=order)

@order.route('/order/<int:order_id>/delete', methods=['POST'])
@login_required
def delete(order_id):
    """删除订单"""
    order = Order.query.get_or_404(order_id)
    
    # 检查是否是当前用户的订单
    if order.user_id != current_user.id and not current_user.is_admin():
        flash('您没有权限删除此订单。', 'danger')
        return redirect(url_for('order.list'))
    
    # 删除订单
    db.session.delete(order)
    db.session.commit()
    
    flash('订单删除成功！', 'success')
    return redirect(url_for('order.list'))


