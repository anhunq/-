#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试订单删除功能，验证级联删除是否正常工作
"""

from app import create_app, db
from app.models import User, Product, Order, OrderItem

# 创建应用实例
app = create_app()

with app.app_context():
    try:
        # 创建测试用户
        print("创建测试用户...")
        user = User.query.filter_by(email='test_delete@example.com').first()
        if not user:
            user = User(username='test_delete', email='test_delete@example.com', password='password123')
            db.session.add(user)
            db.session.commit()
        print(f"使用用户: {user.username} (ID: {user.id})")
        
        # 创建测试商品
        print("\n创建测试商品...")
        product = Product.query.filter_by(name='测试商品').first()
        if not product:
            product = Product(
                name='测试商品',
                description='这是一个测试商品',
                price=100.00,
                stock=100,
                category='test'  # 使用字符串分类
            )
            db.session.add(product)
            db.session.commit()
        print(f"使用商品: {product.name} (ID: {product.id})")
        
        # 创建测试订单
        print("\n创建测试订单...")
        order = Order(user_id=user.id, total=product.price, status='pending')
        db.session.add(order)
        db.session.commit()
        print(f"创建订单: ID {order.id}")
        
        # 添加订单项
        print("添加订单项...")
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=1,
            price=product.price
        )
        db.session.add(order_item)
        db.session.commit()
        print(f"添加订单项: ID {order_item.id}")
        
        # 验证订单项存在
        print("\n验证订单项存在...")
        order_items_count = OrderItem.query.filter_by(order_id=order.id).count()
        print(f"订单 {order.id} 的订单项数量: {order_items_count}")
        
        # 删除订单（应该级联删除订单项）
        print("\n删除订单...")
        db.session.delete(order)
        db.session.commit()
        print(f"订单 {order.id} 删除成功")
        
        # 验证订单和订单项是否都已删除
        print("\n验证订单和订单项是否都已删除...")
        deleted_order = Order.query.get(order.id)
        deleted_order_items_count = OrderItem.query.filter_by(order_id=order.id).count()
        
        if not deleted_order:
            print("✅ 订单已成功删除")
        else:
            print("❌ 订单删除失败")
        
        if deleted_order_items_count == 0:
            print("✅ 订单项已成功级联删除")
        else:
            print(f"❌ 订单项级联删除失败，仍有 {deleted_order_items_count} 个订单项")
        
        print("\n🎉 测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        db.session.rollback()
    finally:
        # 清理测试数据
        print("\n清理测试数据...")
        try:
            # 删除测试用户的所有订单和订单项
            if 'user' in locals():
                orders = Order.query.filter_by(user_id=user.id).all()
                for o in orders:
                    # 先删除订单项
                    OrderItem.query.filter_by(order_id=o.id).delete()
                    # 再删除订单
                    db.session.delete(o)
                # 删除测试用户
                db.session.delete(user)
            
            # 删除测试商品
            if 'product' in locals():
                # 检查是否有其他订单使用该商品
                if OrderItem.query.filter_by(product_id=product.id).count() == 0:
                    db.session.delete(product)
            
            db.session.commit()
            print("测试数据清理完成")
        except Exception as e:
            print(f"清理测试数据时出错: {e}")
            db.session.rollback()
