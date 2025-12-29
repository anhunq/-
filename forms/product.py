# app/forms/product.py

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FloatField, IntegerField, FileField, SubmitField
from wtforms.validators import DataRequired, NumberRange


class ProductForm(FlaskForm):
    """商品表单"""
    name = StringField('商品名称', validators=[DataRequired()])
    description = TextAreaField('商品描述', validators=[DataRequired()])
    price = FloatField('商品价格', validators=[DataRequired(), NumberRange(min=0.01)])
    discount = FloatField('商品折扣(百分比)', validators=[NumberRange(min=0, max=100)], default=0)
    stock = IntegerField('商品库存', validators=[DataRequired(), NumberRange(min=0)])
    image = FileField('商品图片')
    submit = SubmitField('保存')
