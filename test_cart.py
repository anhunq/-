# 测试购物车功能
from app import create_app, db
from app.models import User, Product, Cart
from flask_bcrypt import Bcrypt

# 创建应用实例
app = create_app('development')
bcrypt = Bcrypt(app)

# 创建测试应用上下文
with app.app_context():
    # 确保数据库已创建
    db.create_all()
    
    # 创建测试用户（如果不存在）
    user = User.query.filter_by(email='test@example.com').first()
    if not user:
        hashed_password = bcrypt.generate_password_hash('testpassword').decode('utf-8')
        user = User(username='testuser', email='test@example.com', password=hashed_password)
        db.session.add(user)
        db.session.commit()
    
    # 获取第一个商品
    product = Product.query.first()
    if not product:
        print("没有商品，请先添加商品")
        exit()
    
    print(f"测试用户: {user.username}")
    print(f"测试商品: {product.name}")
    
    # 清除用户的购物车
    Cart.query.filter_by(user_id=user.id).delete()
    db.session.commit()
    print("\n已清除购物车")
    
    # 添加商品到购物车
    cart_item = Cart(user_id=user.id, product_id=product.id, quantity=2)
    db.session.add(cart_item)
    db.session.commit()
    
    # 检查购物车
    cart_items = Cart.query.filter_by(user_id=user.id).all()
    print(f"\n购物车中商品数量: {len(cart_items)}")
    
    for item in cart_items:
        product = Product.query.get(item.product_id)
        print(f"商品: {product.name}, 数量: {item.quantity}")
    
    print("\n购物车功能测试完成！")