#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试商品详情页面渲染
"""

from app import create_app, db
from app.models import User, Product
from flask_login import login_user

# 创建应用实例
app = create_app()

with app.app_context():
    try:
        # 获取一个测试用户
        user = User.query.first()
        if not user:
            print("❌ 没有找到用户，请先创建用户")
            exit(1)
        print(f"使用用户: {user.username} (ID: {user.id})")
        
        # 获取一个测试商品
        product = Product.query.first()
        if not product:
            print("❌ 没有找到商品，请先创建商品")
            exit(1)
        print(f"使用商品: {product.name} (ID: {product.id})")
        
        # 测试商品详情页面渲染
        print("\n测试商品详情页面渲染...")
        client = app.test_client()
        
        # 手动登录用户
        with client.session_transaction() as sess:
            sess['user_id'] = user.id
            sess['_fresh'] = True
        
        response = client.get(f'/product/{product.id}')
        
        if response.status_code == 200:
            print("✅ 商品详情页面渲染成功！")
            print(f"响应状态码: {response.status_code}")
        else:
            print(f"❌ 商品详情页面渲染失败，状态码: {response.status_code}")
            print(f"响应内容: {response.data[:500]}...")
        
        # 测试加入购物车功能
        print("\n测试加入购物车功能...")
        response = client.post(f'/cart/add/{product.id}', data={'quantity': 1})
        
        if response.status_code in [200, 302]:  # 200或302都是成功的响应
            print("✅ 加入购物车功能测试成功！")
            print(f"响应状态码: {response.status_code}")
        else:
            print(f"❌ 加入购物车功能测试失败，状态码: {response.status_code}")
            print(f"响应内容: {response.data[:500]}...")
        
        print("\n🎉 所有测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
