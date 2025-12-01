from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from models import Usuario, Cliente

class RegistroForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repetir Contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Registrarse')
    
    def validate_username(self, username):
        user = Usuario.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('El nombre de usuario ya está en uso.')
    
    def validate_email(self, email):
        user = Usuario.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('El email ya está registrado.')

class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar Sesión')

class ClienteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    identificacion = StringField('Identificación', validators=[DataRequired(), Length(max=50)])
    submit = SubmitField('Guardar')

class VehiculoForm(FlaskForm):
    placa = StringField('Placa', validators=[DataRequired(), Length(max=20)])
    tipo_vehiculo = SelectField('Tipo de Vehículo', choices=[
        ('automóvil', 'Automóvil'),
        ('moto', 'Moto'),
        ('otro', 'Otro')
    ], validators=[DataRequired()])
    id_cliente = SelectField('Cliente', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar')

class RegistroEntradaForm(FlaskForm):
    placa = SelectField('Placa del Vehículo', coerce=str, validators=[DataRequired()])
    submit = SubmitField('Registrar Entrada')

class RegistroSalidaForm(FlaskForm):
    id_registro = SelectField('Registro Activo', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Registrar Salida y Pagar')