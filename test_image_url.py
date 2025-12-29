from app import create_app
from app.models import Product

app = create_app()

with app.app_context():
    # 获取前几个商品进行测试
    products = Product.query.limit(5).all()
    
    for product in products:
        print(f"商品名称: {product.name}")
        print(f"image字段: {product.image}")
        print(f"image_url: {product.image_url}")
        print(f"image_url类型: {type(product.image_url)}")
        print(f"image_url长度: {len(product.image_url)}")
        print(f"image_url前100字符: {product.image_url[:100]}...")
        print("=" * 50)
