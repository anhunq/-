# app/routes/user.py

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import User, Address
from app.models.order import Order
from app.models.favorite import Favorite
from app.models.coupon import UserCoupon
from app.forms.user import AddressForm, ChangePasswordForm
import datetime

# 创建蓝图
user_bp = Blueprint('user', __name__, url_prefix='/user')

@user_bp.route('/dashboard/<active>', methods=['GET', 'POST'])
@user_bp.route('/dashboard', defaults={'active': 'profile'}, methods=['GET', 'POST'])
@login_required
def dashboard(active):
    """统一的用户中心仪表盘"""
    change_password_form = ChangePasswordForm()
    
    # 处理密码修改请求
    if request.method == 'POST' and 'old_password' in request.form:
        if change_password_form.validate_on_submit():
            # 验证当前密码
            if not current_user.verify_password(change_password_form.old_password.data):
                flash('当前密码不正确', 'danger')
            else:
                # 更新密码
                current_user.set_password(change_password_form.new_password.data)
                db.session.commit()
                flash('密码已更新', 'success')
        return redirect(url_for('user.dashboard', active='settings'))
    
    # 处理基本信息更新
    if request.method == 'POST' and 'username' in request.form:
        username = request.form['username']
        email = request.form['email']
        
        # 验证数据
        if not username or not email:
            flash('用户名和邮箱不能为空', 'danger')
            return redirect(url_for('user.dashboard', active='settings'))
        
        # 检查用户名是否已被使用
        existing_user = User.query.filter_by(username=username).first()
        if existing_user and existing_user.id != current_user.id:
            flash('用户名已被使用', 'danger')
            return redirect(url_for('user.dashboard', active='settings'))
        
        # 检查邮箱是否已被使用
        existing_email = User.query.filter_by(email=email).first()
        if existing_email and existing_email.id != current_user.id:
            flash('邮箱已被使用', 'danger')
            return redirect(url_for('user.dashboard', active='settings'))
        
        # 更新用户信息
        current_user.username = username
        current_user.email = email
        db.session.commit()
        flash('个人信息已更新', 'success')
        return redirect(url_for('user.dashboard', active='settings'))
    
    # 加载对应内容的数据
    data = {}
    
    if active == 'orders':
        data['orders'] = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    
    elif active == 'favorites':
        page = request.args.get('page', 1, type=int)
        favorites = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.created_at.desc()).paginate(page=page, per_page=8)
        data['favorites'] = favorites
    
    elif active == 'coupons':
        data['user_coupons'] = UserCoupon.query.filter_by(user_id=current_user.id).all()
        data['current_time'] = datetime.datetime.now()
    
    elif active == 'addresses':
        data['addresses'] = Address.query.filter_by(user_id=current_user.id).order_by(Address.is_default.desc()).all()
    
    # 添加通用数据
    data['change_password_form'] = change_password_form
    
    return render_template('user/dashboard.html', active=active, **data)


# 保留原有的路由，确保兼容性
@user_bp.route('/profile')
@login_required
def profile():
    return redirect(url_for('user.dashboard', active='profile'))


@user_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    return redirect(url_for('user.dashboard', active='settings'))


@user_bp.route('/change_password', methods=['POST'])
@login_required
def change_password():
    return redirect(url_for('user.dashboard', active='settings'))


@user_bp.route('/addresses')
@login_required
def addresses():
    return redirect(url_for('user.dashboard', active='addresses'))


@user_bp.route('/addresses/add', methods=['GET', 'POST'])
@login_required
def add_address():
    """添加新地址"""
    form = AddressForm()
    if form.validate_on_submit():
        # 如果设置为默认地址，将其他地址的默认状态取消
        if form.is_default.data:
            Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
        
        # 创建新地址
        new_address = Address(
            recipient_name=form.recipient_name.data,
            phone=form.phone.data,
            province=form.province.data,
            city=form.city.data,
            district=form.district.data,
            detail_address=form.detail_address.data,
            is_default=form.is_default.data,
            user_id=current_user.id
        )
        
        db.session.add(new_address)
        db.session.commit()
        
        flash('地址添加成功', 'success')
        return redirect(url_for('user.dashboard', active='addresses'))
    
    return render_template('user/address_form.html', title='添加地址', form=form)


@user_bp.route('/addresses/edit/<int:address_id>', methods=['GET', 'POST'])
@login_required
def edit_address(address_id):
    """编辑地址"""
    address = Address.query.get_or_404(address_id)
    
    # 确保只有地址所有者可以编辑
    if address.user_id != current_user.id:
        flash('无权编辑该地址', 'danger')
        return redirect(url_for('user.dashboard', active='addresses'))
    
    form = AddressForm(obj=address)
    if form.validate_on_submit():
        # 如果设置为默认地址，将其他地址的默认状态取消
        if form.is_default.data:
            Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
        
        # 更新地址信息
        address.recipient_name = form.recipient_name.data
        address.phone = form.phone.data
        address.province = form.province.data
        address.city = form.city.data
        address.district = form.district.data
        address.detail_address = form.detail_address.data
        address.is_default = form.is_default.data
        
        db.session.commit()
        
        flash('地址更新成功', 'success')
        return redirect(url_for('user.dashboard', active='addresses'))
    
    return render_template('user/address_form.html', title='编辑地址', form=form)


@user_bp.route('/addresses/delete/<int:address_id>', methods=['POST'])
@login_required
def delete_address(address_id):
    """删除地址"""
    address = Address.query.get_or_404(address_id)
    
    # 确保只有地址所有者可以删除
    if address.user_id != current_user.id:
        flash('无权删除该地址', 'danger')
        return redirect(url_for('user.dashboard', active='addresses'))
    
    db.session.delete(address)
    db.session.commit()
    
    flash('地址删除成功', 'success')
    return redirect(url_for('user.dashboard', active='addresses'))


@user_bp.route('/addresses/set_default/<int:address_id>')
@login_required
def set_default(address_id):
    """设置默认地址"""
    address = Address.query.get_or_404(address_id)
    
    # 确保只有地址所有者可以设置
    if address.user_id != current_user.id:
        flash('无权操作该地址', 'danger')
        return redirect(url_for('user.dashboard', active='addresses'))
    
    # 将所有地址的默认状态取消
    Address.query.filter_by(user_id=current_user.id).update({'is_default': False})
    
    # 设置当前地址为默认
    address.is_default = True
    db.session.commit()
    
    flash('默认地址设置成功', 'success')
    return redirect(url_for('user.dashboard', active='addresses'))


@user_bp.route('/add_address', methods=['GET', 'POST'])
@login_required
def add_address_legacy():
    """兼容旧版添加地址路由"""
    return redirect(url_for('user.add_address'))


@user_bp.route('/edit_address/<int:address_id>', methods=['GET', 'POST'])
@login_required
def edit_address_legacy(address_id):
    """兼容旧版编辑地址路由"""
    return redirect(url_for('user.edit_address', address_id=address_id))


@user_bp.route('/delete_address/<int:address_id>', methods=['POST'])
@login_required
def delete_address_legacy(address_id):
    """兼容旧版删除地址路由"""
    return redirect(url_for('user.delete_address', address_id=address_id))


@user_bp.route('/set_default/<int:address_id>')
@login_required
def set_default_legacy(address_id):
    """兼容旧版设置默认地址路由"""
    return redirect(url_for('user.set_default', address_id=address_id))
