import requests
from app import create_app, db
from app.models import Product

# 创建应用实例
app = create_app()

# 在应用上下文内执行
def test_image_access():
    with app.app_context():
        # 获取所有商品
        products = Product.query.all()
        print(f"共有 {len(products)} 个商品")
        print("=" * 50)
        
        # 测试每个商品的图片是否可以访问
        success_count = 0
        fail_count = 0
        
        for i, product in enumerate(products, 1):
            image_url = product.image_url
            full_url = f"http://127.0.0.1:5000{image_url}"
            
            print(f"\n商品 {i}: {product.name}")
            print(f"  图片URL: {image_url}")
            print(f"  完整URL: {full_url}")
            
            try:
                # 发送请求获取图片
                response = requests.get(full_url, timeout=5)
                if response.status_code == 200:
                    print(f"  ✓ 访问成功 (状态码: {response.status_code})")
                    print(f"  内容类型: {response.headers.get('Content-Type')}")
                    print(f"  内容长度: {len(response.content)} 字节")
                    success_count += 1
                else:
                    print(f"  ✗ 访问失败 (状态码: {response.status_code})")
                    fail_count += 1
            except Exception as e:
                print(f"  ✗ 访问失败: {str(e)}")
                fail_count += 1
        
        print("\n" + "=" * 50)
        print(f"测试结果: 成功 {success_count} 个, 失败 {fail_count} 个")

if __name__ == "__main__":
    test_image_access()