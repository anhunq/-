# run.py

import traceback
from app import create_app, db

try:
    app = create_app()
    
    if __name__ == '__main__':
        # 创建数据库表
        with app.app_context():
            db.create_all()
        
        # 启动应用
        app.run(debug=True)
except Exception as e:
    print(f"Error occurred: {e}")
    traceback.print_exc()
