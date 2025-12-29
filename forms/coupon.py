# app/forms/coupon.py

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FloatField, IntegerField, SelectField, DateTimeLocalField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length


class CouponForm(FlaskForm):
    """优惠券表单"""
    name = StringField('优惠券名称', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('优惠券描述', validators=[DataRequired()])
    discount_type = SelectField('折扣类型', choices=[('percentage', '百分比折扣'), ('fixed', '固定金额折扣')], validators=[DataRequired()])
    discount_value = FloatField('折扣值', validators=[DataRequired(), NumberRange(min=0.01)])
    min_order_amount = FloatField('最低订单金额', validators=[NumberRange(min=0)], default=0)
    max_usage = IntegerField('最大使用次数', validators=[NumberRange(min=1)], default=100)
    start_time = DateTimeLocalField('开始时间', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    end_time = DateTimeLocalField('结束时间', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    submit = SubmitField('保存')
