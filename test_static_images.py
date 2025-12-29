import requests
import os

# 测试本地静态图片URL
base_url = 'http://localhost:5000/static/images/'

# 获取images目录下的所有SVG文件
image_files = [f for f in os.listdir('app/static/images') if f.endswith('.svg')][:5]  # 只测试前5个

for image_file in image_files:
    image_url = base_url + image_file
    try:
        response = requests.get(image_url)
        print(f"测试图片: {image_file}")
        print(f"URL: {image_url}")
        print(f"状态码: {response.status_code}")
        print(f"响应头: {response.headers.get('Content-Type')}")
        if response.status_code == 200:
            print(f"图片大小: {len(response.content)} 字节")
            print("✓ 图片可以正常访问")
        else:
            print("✗ 图片访问失败")
    except Exception as e:
        print(f"✗ 访问图片时发生错误: {e}")
    print("=" * 50)
