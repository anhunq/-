import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    # 创建管理员用户
    admin = User(username='admin', email='admin@example.com', role='admin')
    admin.password = 'admin123'  # 设置密码
    
    # 检查是否已存在相同用户名或邮箱的用户
    existing_user = User.query.filter_by(username='admin').first()
    existing_email = User.query.filter_by(email='admin@example.com').first()
    
    if existing_user:
        print('管理员用户已存在')
    elif existing_email:
        print('该邮箱已被注册')
    else:
        db.session.add(admin)
        db.session.commit()
        print('管理员用户创建成功！')
        print(f'用户名: {admin.username}')
        print(f'邮箱: {admin.email}')
        print(f'角色: {admin.role}')
