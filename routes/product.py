# app/routes/product.py

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Product, Favorite
from app.forms import ProductForm
import os
from werkzeug.utils import secure_filename

# 创建蓝图
product = Blueprint('product', __name__)


@product.route('/')
@product.route('/products')
def list():
    """商品列表"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category')
    search_query = request.args.get('search')
    sort_by = request.args.get('sort_by', 'default')
    
    # 构建查询
    query = Product.query
    
    # 应用分类筛选
    if category:
        query = query.filter_by(category=category)
    
    # 应用搜索筛选
    if search_query:
        # 移除搜索词中的所有空格
        search_query_no_space = search_query.replace(' ', '')
        # 使用数据库函数移除商品名中的空格并进行模糊匹配
        from sqlalchemy import func
        # 对于SQLite，使用replace函数；对于其他数据库可能需要调整
        query = query.filter(func.replace(Product.name, ' ', '').like(f'%{search_query_no_space}%'))
    
    # 应用排序
    if sort_by == 'price_asc':
        query = query.order_by(Product.price.asc())
    elif sort_by == 'price_desc':
        query = query.order_by(Product.price.desc())
    elif sort_by == 'newest':
        query = query.order_by(Product.id.desc())  # 假设ID越大越新
    elif sort_by == 'oldest':
        query = query.order_by(Product.id.asc())
    # 默认排序（可以根据需要调整）
    else:
        query = query.order_by(Product.id.desc())
    
    # 执行分页查询
    products = query.paginate(page=page, per_page=8)
    
    return render_template('product/list.html', products=products, current_category=category, search_query=search_query, sort_by=sort_by)


@product.route('/product/<int:product_id>')
def detail(product_id):
    """商品详情"""
    product = Product.query.get_or_404(product_id)
    
    # 获取相关商品（同分类且不同ID的商品，最多4个）
    related_products = Product.query.filter(
        Product.category == product.category,
        Product.id != product.id,
        Product.stock > 0
    ).limit(4).all()
    
    return render_template('product/detail.html', product=product, related_products=related_products)


@product.route('/product/create', methods=['GET', 'POST'])
@login_required
def create():
    """创建商品"""
    # 检查是否是管理员
    if not current_user.is_admin():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('product.list'))
    
    form = ProductForm()
    
    if form.validate_on_submit():
        # 处理图片上传
        image_filename = None
        if form.image.data:
            image = form.image.data
            image_filename = secure_filename(image.filename)
            # 确保上传目录存在
            upload_dir = os.path.join(current_app.root_path, 'static', 'images')
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            # 保存图片
            image_path = os.path.join(upload_dir, image_filename)
            image.save(image_path)
        
        # 创建新商品
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            discount=form.discount.data,
            stock=form.stock.data,
            image=image_filename
        )
        
        # 保存到数据库
        db.session.add(product)
        db.session.commit()
        
        flash('商品创建成功！', 'success')
        return redirect(url_for('product.list'))
    
    return render_template('product/create.html', form=form, title='创建商品')

@product.route('/product/<int:product_id>/favorite', methods=['POST'])
@login_required
def add_to_favorites(product_id):
    """添加商品到收藏夹"""
    product = Product.query.get_or_404(product_id)
    
    # 检查是否已经收藏
    existing_favorite = Favorite.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing_favorite:
        flash('该商品已在您的收藏夹中！', 'warning')
    else:
        # 添加到收藏夹
        favorite = Favorite(user_id=current_user.id, product_id=product_id)
        db.session.add(favorite)
        db.session.commit()
        flash('商品已添加到收藏夹！', 'success')
    
    # 检查是否有next参数，用于重定向回之前的页面
    next_url = request.form.get('next')
    if next_url:
        return redirect(next_url)
    
    return redirect(url_for('product.detail', product_id=product_id))

@product.route('/product/<int:product_id>/unfavorite', methods=['POST'])
@login_required
def remove_from_favorites(product_id):
    """从收藏夹移除商品"""
    product = Product.query.get_or_404(product_id)
    
    # 查找收藏记录
    favorite = Favorite.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if favorite:
        db.session.delete(favorite)
        db.session.commit()
        flash('商品已从收藏夹移除！', 'success')
    else:
        flash('该商品不在您的收藏夹中！', 'warning')
    
    # 检查是否有next参数，用于重定向回之前的页面
    next_url = request.form.get('next')
    if next_url:
        return redirect(next_url)
    
    return redirect(url_for('product.detail', product_id=product_id))

@product.route('/favorites')
@login_required
def favorites_list():
    """查看收藏夹"""
    page = request.args.get('page', 1, type=int)
    favorites = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.created_at.desc()).paginate(page=page, per_page=8)
    
    return render_template('product/favorites.html', favorites=favorites)


@product.route('/search-suggestions')
def search_suggestions():
    """提供搜索建议"""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    # 移除搜索词中的空格
    query_no_space = query.replace(' ', '')
    
    # 获取匹配的商品名称（最多5个）
    from sqlalchemy import func
    suggestions = Product.query.filter(
        func.replace(Product.name, ' ', '').like(f'%{query_no_space}%')
    ).with_entities(Product.name).limit(5).all()
    
    # 转换为列表格式返回
    return jsonify([name[0] for name in suggestions])



