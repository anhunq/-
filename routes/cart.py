# app/routes/cart.py

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Cart, Product

# 创建蓝图
cart = Blueprint('cart', __name__)


@cart.route('/cart')
@login_required
def index():
    """查看购物车"""
    cart_items = Cart.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('cart/index.html', cart_items=cart_items, total=total)


@cart.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add(product_id):
    """添加商品到购物车"""
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    # 获取重定向目标页面，默认为首页
    next_page = request.form.get('next', url_for('main.index'))
    
    # 检查库存
    if quantity > product.stock:
        flash(f'库存不足，当前库存为 {product.stock} 件。', 'danger')
        return redirect(next_page)
    
    # 检查购物车中是否已有该商品
    cart_item = Cart.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if cart_item:
        # 更新数量
        new_quantity = cart_item.quantity + quantity
        if new_quantity > product.stock:
            flash(f'购物车中该商品数量加上新添加的数量超过了库存，当前库存为 {product.stock} 件。', 'danger')
            return redirect(next_page)
        cart_item.quantity = new_quantity
    else:
        # 添加新商品
        cart_item = Cart(user_id=current_user.id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)
    
    db.session.commit()
    flash(f'成功将 {product.name} 添加到购物车。', 'success')
    return redirect(next_page)


@cart.route('/cart/update/<int:cart_id>', methods=['POST'])
@login_required
def update(cart_id):
    """更新购物车中商品的数量"""
    cart_item = Cart.query.get_or_404(cart_id)
    
    # 检查是否是当前用户的购物车项
    if cart_item.user_id != current_user.id:
        flash('您没有权限修改此购物车项。', 'danger')
        return redirect(url_for('cart.index'))
    
    quantity = int(request.form.get('quantity', 1))
    
    # 检查库存
    if quantity > cart_item.product.stock:
        flash(f'库存不足，当前库存为 {cart_item.product.stock} 件。', 'danger')
        return redirect(url_for('cart.index'))
    
    if quantity <= 0:
        # 删除商品
        db.session.delete(cart_item)
        flash(f'成功将 {cart_item.product.name} 从购物车中删除。', 'success')
    else:
        # 更新数量
        cart_item.quantity = quantity
        flash(f'成功更新 {cart_item.product.name} 的数量。', 'success')
    
    db.session.commit()
    return redirect(url_for('cart.index'))


@cart.route('/cart/delete/<int:cart_id>', methods=['POST'])
@login_required
def delete(cart_id):
    """从购物车中删除商品"""
    cart_item = Cart.query.get_or_404(cart_id)
    
    # 检查是否是当前用户的购物车项
    if cart_item.user_id != current_user.id:
        flash('您没有权限修改此购物车项。', 'danger')
        return redirect(url_for('cart.index'))
    
    product_name = cart_item.product.name
    db.session.delete(cart_item)
    db.session.commit()
    
    flash(f'成功将 {product_name} 从购物车中删除。', 'success')
    return redirect(url_for('cart.index'))


@cart.route('/cart/clear', methods=['POST'])
@login_required
def clear():
    """清空购物车"""
    Cart.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    
    flash('成功清空购物车。', 'success')
    return redirect(url_for('cart.index'))
