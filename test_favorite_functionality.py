from app import create_app, db
from app.models import User, Product, Favorite
import datetime

def test_favorite_functionality():
    app = create_app()
    with app.app_context():
        try:
            # 使用现有的用户（ID为1）
            user = User.query.get(1)
            if not user:
                print("没有找到用户ID为1的用户")
                return False
            print(f"使用用户: {user.username}")
            
            # 使用现有的商品（ID为1）
            product = Product.query.get(1)
            if not product:
                print("没有找到商品ID为1的商品")
                return False
            print(f"使用商品: {product.name}")
            
            # 测试添加收藏
            print("\n测试添加收藏...")
            favorite = Favorite.query.filter_by(user_id=user.id, product_id=product.id).first()
            if not favorite:
                favorite = Favorite(
                    user_id=user.id,
                    product_id=product.id,
                    created_at=datetime.datetime.utcnow()
                )
                db.session.add(favorite)
                db.session.commit()
                print("添加收藏成功")
            else:
                print("商品已在收藏夹中")
            
            # 测试获取用户收藏
            print("\n测试获取用户收藏...")
            favorites = user.favorites
            print(f"用户共有 {len(favorites)} 个收藏")
            for fav in favorites:
                print(f"收藏商品: {fav.product.name}")
            
            # 测试取消收藏
            print("\n测试取消收藏...")
            favorite = Favorite.query.filter_by(user_id=user.id, product_id=product.id).first()
            if favorite:
                db.session.delete(favorite)
                db.session.commit()
                print("取消收藏成功")
            else:
                print("收藏不存在")
            
            # 再次检查用户收藏
            favorites = user.favorites
            print(f"取消收藏后，用户共有 {len(favorites)} 个收藏")
            
            return True
        except Exception as e:
            print(f"测试过程中出错: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    test_favorite_functionality()
