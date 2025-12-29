# app/routes/admin.py

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Product, Order, OrderItem, Coupon
from app.forms import ProductForm, CouponForm

# 创建蓝图
admin = Blueprint('admin', __name__, url_prefix='/admin')


# 后台管理首页
@admin.route('/')
@login_required
def index():
    """后台管理首页"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    return render_template('admin/index.html')


# 商品管理
@admin.route('/products')
@login_required
def product_list():
    """商品列表管理"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    page = request.args.get('page', 1, type=int)
    products = Product.query.paginate(page=page, per_page=10)
    return render_template('admin/products.html', products=products)


@admin.route('/products/add', methods=['GET', 'POST'])
@login_required
def product_add():
    """添加商品"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            discount=form.discount.data,
            stock=form.stock.data,
            image=form.image.data.filename if form.image.data else None
        )
        db.session.add(product)
        db.session.commit()
        flash('商品添加成功！', 'success')
        return redirect(url_for('admin.product_list'))
    return render_template('admin/product_form.html', form=form, title='添加商品')


@admin.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def product_edit(product_id):
    """编辑商品"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    product = Product.query.get_or_404(product_id)
    form = ProductForm()
    
    # 手动设置表单值
    if request.method == 'GET':
        form.name.data = product.name
        form.description.data = product.description
        form.price.data = float(product.price)
        form.discount.data = float(product.discount) if product.discount else 0
        form.stock.data = product.stock
    
    if form.validate_on_submit():
        # 更新商品信息
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.discount = form.discount.data
        product.stock = form.stock.data
        if form.image.data:
            product.image = form.image.data.filename
        db.session.commit()
        flash('商品更新成功！', 'success')
        return redirect(url_for('admin.product_list'))
    
    return render_template('admin/product_form.html', form=form, title='编辑商品', product=product)


@admin.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
def product_delete(product_id):
    """删除商品"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('商品删除成功！', 'success')
    return redirect(url_for('admin.product_list'))


# 订单管理
@admin.route('/orders')
@login_required
def order_list():
    """订单列表管理"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('order.list'))
    
    page = request.args.get('page', 1, type=int)
    orders = Order.query.order_by(Order.created_at.desc()).paginate(page=page, per_page=10)
    return render_template('admin/orders.html', orders=orders)


@admin.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    """查看订单详情"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('order.list'))
    
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_detail.html', order=order)


@admin.route('/orders/<int:order_id>/status', methods=['POST'])
@login_required
def update_order_status(order_id):
    """更新订单状态"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('order.list'))
    
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'shipped', 'completed', 'cancelled']:
        order.status = new_status
        db.session.commit()
        flash('订单状态更新成功！', 'success')
    else:
        flash('无效的订单状态。', 'danger')
    
    return redirect(url_for('admin.order_detail', order_id=order.id))


# 优惠券管理
@admin.route('/coupons')
@login_required
def coupon_list():
    """优惠券列表管理"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    page = request.args.get('page', 1, type=int)
    coupons = Coupon.query.order_by(Coupon.created_at.desc()).paginate(page=page, per_page=10)
    return render_template('admin/coupons.html', coupons=coupons)


@admin.route('/coupons/add', methods=['GET', 'POST'])
@login_required
def coupon_add():
    """添加优惠券"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    form = CouponForm()
    if form.validate_on_submit():
        # 转换折扣类型，模型中用amount和percentage，表单中用fixed和percentage
        discount_type = 'amount' if form.discount_type.data == 'fixed' else 'percentage'
        
        coupon = Coupon(
            name=form.name.data,
            description=form.description.data,
            discount_type=discount_type,
            discount_value=form.discount_value.data,
            minimum_amount=form.min_order_amount.data,
            start_date=form.start_time.data,
            end_date=form.end_time.data
        )
        db.session.add(coupon)
        db.session.commit()
        flash('优惠券添加成功！', 'success')
        return redirect(url_for('admin.coupon_list'))
    return render_template('admin/coupon_form.html', form=form, title='添加优惠券')


@admin.route('/coupons/edit/<int:coupon_id>', methods=['GET', 'POST'])
@login_required
def coupon_edit(coupon_id):
    """编辑优惠券"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    coupon = Coupon.query.get_or_404(coupon_id)
    form = CouponForm()
    
    # 手动设置表单值
    if request.method == 'GET':
        form.name.data = coupon.name
        form.description.data = coupon.description
        # 转换折扣类型，模型中用amount和percentage，表单中用fixed和percentage
        form.discount_type.data = 'fixed' if coupon.discount_type == 'amount' else 'percentage'
        form.discount_value.data = float(coupon.discount_value)
        form.min_order_amount.data = float(coupon.minimum_amount) if coupon.minimum_amount else 0
        form.start_time.data = coupon.start_date
        form.end_time.data = coupon.end_date
    
    if form.validate_on_submit():
        # 更新优惠券信息
        coupon.name = form.name.data
        coupon.description = form.description.data
        # 转换折扣类型
        coupon.discount_type = 'amount' if form.discount_type.data == 'fixed' else 'percentage'
        coupon.discount_value = form.discount_value.data
        coupon.minimum_amount = form.min_order_amount.data
        coupon.start_date = form.start_time.data
        coupon.end_date = form.end_time.data
        
        db.session.commit()
        flash('优惠券更新成功！', 'success')
        return redirect(url_for('admin.coupon_list'))
    
    return render_template('admin/coupon_form.html', form=form, title='编辑优惠券', coupon=coupon)


@admin.route('/coupons/delete/<int:coupon_id>', methods=['POST'])
@login_required
def coupon_delete(coupon_id):
    """删除优惠券"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    coupon = Coupon.query.get_or_404(coupon_id)
    db.session.delete(coupon)
    db.session.commit()
    flash('优惠券删除成功！', 'success')
    return redirect(url_for('admin.coupon_list'))


@admin.route('/coupons/toggle/<int:coupon_id>', methods=['POST'])
@login_required
def toggle_coupon_status(coupon_id):
    """切换优惠券状态"""
    if not current_user.is_admin():
        flash('您没有管理员权限。', 'danger')
        return redirect(url_for('product.list'))
    
    coupon = Coupon.query.get_or_404(coupon_id)
    coupon.is_active = not coupon.is_active
    db.session.commit()
    flash(f'优惠券{"激活" if coupon.is_active else "停用"}成功！', 'success')
    return redirect(url_for('admin.coupon_list'))