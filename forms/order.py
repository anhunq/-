# app/forms/order.py

from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import Optional, DataRequired


class OrderForm(FlaskForm):
    """订单表单"""
    address_id = SelectField('选择收货地址', coerce=int, validators=[DataRequired('请选择收货地址')])
    coupon_id = SelectField('选择优惠券', coerce=int, validators=[Optional()])
    payment_method = SelectField('选择支付方式', coerce=str, validators=[DataRequired('请选择支付方式')])
    submit = SubmitField('确认下单')
