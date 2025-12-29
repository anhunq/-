from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    # 创建普通用户
    normal_user = User(username='user', email='user@example.com', role='user')
    normal_user.password = 'user123'  # 设置密码
    
    # 检查是否已存在相同用户名或邮箱的用户
    existing_user = User.query.filter_by(username='user').first()
    existing_email = User.query.filter_by(email='user@example.com').first()
    
    if existing_user:
        print('普通用户已存在')
    elif existing_email:
        print('该邮箱已被注册')
    else:
        db.session.add(normal_user)
        db.session.commit()
        print('普通用户创建成功！')
        print(f'用户名: {normal_user.username}')
        print(f'邮箱: {normal_user.email}')
        print(f'角色: {normal_user.role}')
