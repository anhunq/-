# 创建测试账号脚本
# 运行方式：python create_user.py

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User

# 创建应用实例
app = create_app()

# 使用应用上下文
with app.app_context():
    # 定义要创建的用户信息
    username = "testuser"
    email = "test@example.com"
    password = "test123456"  # 密码长度至少6位
    
    print(f"正在创建用户：")
    print(f"用户名：{username}")
    print(f"邮箱：{email}")
    print(f"密码：{password}")
    
    # 检查用户名是否已存在
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        print("\n错误：用户名已存在！")
        sys.exit(1)
    
    # 检查邮箱是否已存在
    existing_email = User.query.filter_by(email=email).first()
    if existing_email:
        print("\n错误：邮箱已存在！")
        sys.exit(1)
    
    # 创建新用户
    new_user = User(
        username=username,
        email=email,
        password=password
    )
    
    # 保存到数据库
    db.session.add(new_user)
    db.session.commit()
    
    print("\n用户创建成功！")
    print("您可以使用以下信息登录：")
    print(f"邮箱：{email}")
    print(f"密码：{password}")