# add_coupons.py

from app import create_app, db
from app.models import Coupon
import decimal
from datetime import datetime, timedelta

def add_coupons():
    """添加几张新的优惠券"""
    app = create_app()
    
    with app.app_context():
        # 创建新的优惠券
        coupons = [
            {
                'name': '新用户专享满100减20',
                'description': '仅限新用户使用的优惠券',
                'discount_type': 'amount',
                'discount_value': decimal.Decimal('20.00'),
                'minimum_amount': decimal.Decimal('100.00'),
                'maximum_discount': None,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=30)  # 有效期30天
            },
            {
                'name': '全场8折优惠券',
                'description': '全场商品享受8折优惠',
                'discount_type': 'percentage',
                'discount_value': decimal.Decimal('20.00'),  # 8折即优惠20%
                'minimum_amount': decimal.Decimal('99.00'),
                'maximum_discount': decimal.Decimal('200.00'),  # 最多优惠200元
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=14)  # 有效期14天
            },
            {
                'name': '数码产品满1500减300',
                'description': '数码产品专用优惠券',
                'discount_type': 'amount',
                'discount_value': decimal.Decimal('300.00'),
                'minimum_amount': decimal.Decimal('1500.00'),
                'maximum_discount': None,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=60)  # 有效期60天
            },
            {
                'name': '无门槛5元优惠券',
                'description': '无需满足最低消费金额',
                'discount_type': 'amount',
                'discount_value': decimal.Decimal('5.00'),
                'minimum_amount': decimal.Decimal('0.00'),  # 无门槛
                'maximum_discount': None,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=7)  # 有效期7天
            },
            {
                'name': '美妆护肤满500减150',
                'description': '美妆护肤产品专用优惠券',
                'discount_type': 'amount',
                'discount_value': decimal.Decimal('150.00'),
                'minimum_amount': decimal.Decimal('500.00'),
                'maximum_discount': None,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=30)  # 有效期30天
            }
        ]
        
        coupon_added_count = 0
        print(f"开始处理{len(coupons)}个优惠券...")
        for i, coupon_data in enumerate(coupons):
            print(f"正在处理第{i+1}个优惠券: {coupon_data['name']}")
            # 检查优惠券是否已存在
            existing_coupon = Coupon.query.filter_by(name=coupon_data['name']).first()
            if not existing_coupon:
                coupon = Coupon(**coupon_data)
                db.session.add(coupon)
                coupon_added_count += 1
                print(f"已添加优惠券: {coupon_data['name']}")
            else:
                print(f"优惠券 {coupon_data['name']} 已存在，跳过")
        
        # 提交事务
        db.session.commit()
        
        print(f"优惠券添加完成！已添加{coupon_added_count}个新优惠券。")
        print(f"当前数据库中共有{Coupon.query.count()}个优惠券。")

if __name__ == '__main__':
    add_coupons()
