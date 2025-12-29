# app/forms/user.py

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
import re
from app.models import User


class LoginForm(FlaskForm):
    """用户登录表单"""
    email = StringField('邮箱', validators=[DataRequired(), Email()])
    password = PasswordField('密码', validators=[DataRequired()])
    submit = SubmitField('登录')


class RegistrationForm(FlaskForm):
    """用户注册表单"""
    username = StringField('用户名', validators=[DataRequired(), Length(min=2, max=50)])
    email = StringField('邮箱', validators=[DataRequired(), Email()])
    password = PasswordField('密码', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('确认密码', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('注册')
    
    def validate_username(self, username):
        """验证用户名是否已存在"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('该用户名已被注册，请选择其他用户名。')
    
    def validate_email(self, email):
        """验证邮箱是否已存在"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('该邮箱已被注册，请选择其他邮箱。')
    
    def validate_password(self, password):
        """验证密码是否包含字母和数字"""
        if not re.search(r'[a-zA-Z]', password.data):
            raise ValidationError('密码必须包含至少一个字母。')
        if not re.search(r'[0-9]', password.data):
            raise ValidationError('密码必须包含至少一个数字。')


class AddressForm(FlaskForm):
    """地址管理表单"""
    recipient_name = StringField('收件人姓名', validators=[DataRequired(), Length(max=50)])
    phone = StringField('手机号码', validators=[DataRequired(), Length(max=20)])
    province = StringField('省份', validators=[DataRequired(), Length(max=50)])
    city = StringField('城市', validators=[DataRequired(), Length(max=50)])
    district = StringField('区/县', validators=[DataRequired(), Length(max=50)])
    detail_address = StringField('详细地址', validators=[DataRequired(), Length(max=200)])
    is_default = BooleanField('设为默认地址', default=False)
    submit = SubmitField('保存地址')


class ChangePasswordForm(FlaskForm):
    """修改密码表单"""
    old_password = PasswordField('当前密码', validators=[DataRequired()])
    new_password = PasswordField('新密码', validators=[DataRequired(), Length(min=6)])
    confirm_new_password = PasswordField('确认新密码', validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('修改密码')
    
    def validate_new_password(self, new_password):
        """验证新密码是否包含字母和数字"""
        if not re.search(r'[a-zA-Z]', new_password.data):
            raise ValidationError('密码必须包含至少一个字母。')
        if not re.search(r'[0-9]', new_password.data):
            raise ValidationError('密码必须包含至少一个数字。')