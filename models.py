from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuario'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Cliente(db.Model):
    __tablename__ = 'cliente'
    id_cliente = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    identificacion = db.Column(db.String(50), unique=True, nullable=False)
    
    vehiculos = db.relationship('Vehiculo', backref='propietario', lazy=True)

class Vehiculo(db.Model):
    __tablename__ = 'vehiculo'
    placa = db.Column(db.String(20), primary_key=True)
    tipo_vehiculo = db.Column(db.String(20), nullable=False)
    id_cliente = db.Column(db.Integer, db.ForeignKey('cliente.id_cliente'), nullable=False)
    
    registros = db.relationship('RegistroEstacionamiento', backref='vehiculo', lazy=True)

class Espacio(db.Model):
    __tablename__ = 'espacio'
    id_espacio = db.Column(db.Integer, primary_key=True)
    estado = db.Column(db.String(20), nullable=False, default='libre')
    
    registros = db.relationship('RegistroEstacionamiento', backref='espacio', lazy=True)

class RegistroEstacionamiento(db.Model):
    __tablename__ = 'registro_estacionamiento'
    id_registro = db.Column(db.Integer, primary_key=True)
    placa = db.Column(db.String(20), db.ForeignKey('vehiculo.placa'), nullable=False)
    id_espacio = db.Column(db.Integer, db.ForeignKey('espacio.id_espacio'), nullable=False)
    hora_ingreso = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    hora_salida = db.Column(db.DateTime, nullable=True)
    monto_pagado = db.Column(db.Float, nullable=True)