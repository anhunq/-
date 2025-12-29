# 测试加入购物车后重定向功能
from app import create_app, db
from app.models import User, Product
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
    
    # 使用测试客户端
    client = app.test_client()
    
    # 将所有请求放在同一个with块内，确保会话保持
    with client as c:
        # 直接设置会话变量模拟登录 - 使用Flask-Login正确的键名
        with c.session_transaction() as sess:
            sess['_user_id'] = str(user.id)  # Flask-Login使用_user_id作为键名
            sess['_fresh'] = True
            sess['_id'] = 'test_id'
            sess['csrf_token'] = 'test_token'
        
        print("\n测试首页加入购物车重定向...")
        # 测试首页加入购物车
        home_url = 'http://localhost/'
        
        # 发送加入购物车请求，带上next参数指向首页
        response = c.post(
            f'/cart/add/{product.id}',
            data={'quantity': 1, 'next': home_url},
            follow_redirects=False
        )
        
        print(f"请求URL: /cart/add/{product.id}")
        print(f"重定向状态码: {response.status_code}")
        print(f"重定向目标: {response.location}")
        
        if response.status_code == 302 and response.location == home_url:
            print("✅ 首页加入购物车后成功重定向回首页！")
        else:
            print("❌ 首页加入购物车后重定向失败！")
        
        print("\n测试商品列表页加入购物车重定向...")
        # 测试商品列表页加入购物车
        list_url = 'http://localhost/products'
        
        # 发送加入购物车请求，带上next参数指向商品列表页
        response = c.post(
            f'/cart/add/{product.id}',
            data={'quantity': 1, 'next': list_url},
            follow_redirects=False
        )
        
        print(f"请求URL: /cart/add/{product.id}")
        print(f"重定向状态码: {response.status_code}")
        print(f"重定向目标: {response.location}")
        
        if response.status_code == 302 and response.location == list_url:
            print("✅ 商品列表页加入购物车后成功重定向回商品列表页！")
        else:
            print("❌ 商品列表页加入购物车后重定向失败！")
        
        print("\n测试商品详情页加入购物车重定向...")
        # 测试商品详情页加入购物车
        detail_url = f'/product/{product.id}'
        
        # 发送加入购物车请求，带上next参数指向商品详情页
        response = c.post(
            f'/cart/add/{product.id}',
            data={'quantity': 1, 'next': detail_url},
            follow_redirects=False
        )
        
        print(f"请求URL: /cart/add/{product.id}")
        print(f"重定向状态码: {response.status_code}")
        print(f"重定向目标: {response.location}")
        
        if response.status_code == 302 and response.location == detail_url:
            print("✅ 商品详情页加入购物车后成功重定向回商品详情页！")
        else:
            print("❌ 商品详情页加入购物车后重定向失败！")
    
    print("\n🎉 所有重定向测试完成！")
