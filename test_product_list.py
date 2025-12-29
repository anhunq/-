from app import create_app
from app.models import Product
import os

app = create_app()

with app.app_context():
    # 模拟商品列表路由的查询逻辑
    page = 1
    per_page = 10
    
    # 构建查询
    query = Product.query
    
    # 分页
    products = query.paginate(page=page, per_page=per_page, error_out=False)
    
    print(f"第 {products.page} 页，共 {products.pages} 页，每页 {products.per_page} 个商品")
    print(f"当前页有 {products.total} 个商品")
    
    # 检查每个商品的数据
    for i, product in enumerate(products.items, 1):
        print(f"\n商品 {i}: {product.name}")
        print(f"  ID: {product.id}")
        print(f"  Price: {product.price}")
        print(f"  Stock: {product.stock}")
        print(f"  Category: {product.category}")
        print(f"  Image: '{product.image}'")
        print(f"  Image exists: {os.path.exists(os.path.join('app', 'static', 'images', product.image))}")
        print(f"  Image URL: '{product.image_url}'")
        print(f"  Image URL starts with /static/images/: {product.image_url.startswith('/static/images/')}")
    
    print("\n测试完成")
