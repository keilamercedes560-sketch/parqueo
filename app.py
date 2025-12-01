from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, Usuario, Cliente, Vehiculo, Espacio, RegistroEstacionamiento
from forms import RegistroForm, LoginForm, ClienteForm, VehiculoForm, RegistroEntradaForm, RegistroSalidaForm
from datetime import datetime
import math

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Función para determinar importe a pagar
def determinar_importe(registro):
    if registro.hora_salida is None:
        return None, "Vehículo aún no ha salido"
    
    tiempo_estancia = (registro.hora_salida - registro.hora_ingreso).total_seconds()
    horas = math.ceil(tiempo_estancia / 3600)
    
    tipo = registro.vehiculo.tipo_vehiculo
    
    if tipo == 'automóvil':
        if horas <= 1:
            tarifa = 5.00
        else:
            tarifa = 5.00 + (horas - 1) * 3.00
    elif tipo == 'moto':
        tarifa = horas * 2.00
    else:
        tarifa = horas * 4.00
    
    return tarifa, None

# Función para asignar espacio
def asignar_espacio():
    espacio_libre = Espacio.query.filter_by(estado='libre').first()
    if espacio_libre:
        espacio_libre.estado = 'ocupado'
        return espacio_libre, None
    else:
        return None, "No hay espacios disponibles"

# Rutas de autenticación
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistroForm()
    if form.validate_on_submit():
        try:
            user = Usuario(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('¡Registro exitoso! Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar usuario: {str(e)}', 'danger')
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = Usuario.query.filter_by(username=form.username.data).first()
        if user is None:
            flash('Usuario no encontrado. Por favor verifica tu nombre de usuario.', 'danger')
        elif not user.check_password(form.password.data):
            flash('Contraseña incorrecta. Por favor intenta de nuevo.', 'danger')
        else:
            login_user(user)
            flash(f'¡Bienvenido de nuevo, {user.username}! Has iniciado sesión correctamente.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    username = current_user.username
    logout_user()
    flash(f'Hasta pronto, {username}. Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('login'))

# Ruta principal
@app.route('/')
@login_required
def index():
    total_clientes = Cliente.query.count()
    total_vehiculos = Vehiculo.query.count()
    espacios_libres = Espacio.query.filter_by(estado='libre').count()
    espacios_ocupados = Espacio.query.filter_by(estado='ocupado').count()
    registros_activos = RegistroEstacionamiento.query.filter_by(hora_salida=None).count()
    
    return render_template('index.html', 
                         total_clientes=total_clientes,
                         total_vehiculos=total_vehiculos,
                         espacios_libres=espacios_libres,
                         espacios_ocupados=espacios_ocupados,
                         registros_activos=registros_activos)

# Rutas de Clientes
@app.route('/clientes', methods=['GET', 'POST'])
@login_required
def clientes():
    form = ClienteForm()
    if form.validate_on_submit():
        try:
            cliente = Cliente(nombre=form.nombre.data, identificacion=form.identificacion.data)
            db.session.add(cliente)
            db.session.commit()
            flash('Cliente registrado exitosamente', 'success')
            return redirect(url_for('clientes'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar cliente: {str(e)}', 'danger')
    
    clientes_list = Cliente.query.all()
    return render_template('clientes.html', form=form, clientes=clientes_list)

@app.route('/clientes/eliminar/<int:id>')
@login_required
def eliminar_cliente(id):
    cliente = Cliente.query.get_or_404(id)
    if cliente.vehiculos:
        flash('No se puede eliminar un cliente con vehículos registrados', 'danger')
    else:
        try:
            db.session.delete(cliente)
            db.session.commit()
            flash('Cliente eliminado exitosamente', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al eliminar cliente: {str(e)}', 'danger')
    return redirect(url_for('clientes'))

# Rutas de Vehículos
@app.route('/vehiculos', methods=['GET', 'POST'])
@login_required
def vehiculos():
    form = VehiculoForm()
    form.id_cliente.choices = [(c.id_cliente, f"{c.nombre} - {c.identificacion}") 
                                for c in Cliente.query.all()]
    
    if form.validate_on_submit():
        try:
            vehiculo = Vehiculo(placa=form.placa.data, 
                              tipo_vehiculo=form.tipo_vehiculo.data,
                              id_cliente=form.id_cliente.data)
            db.session.add(vehiculo)
            db.session.commit()
            flash('Vehículo registrado exitosamente', 'success')
            return redirect(url_for('vehiculos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar vehículo: {str(e)}', 'danger')
    
    vehiculos_list = Vehiculo.query.all()
    return render_template('vehiculos.html', form=form, vehiculos=vehiculos_list)

@app.route('/vehiculos/eliminar/<placa>')
@login_required
def eliminar_vehiculo(placa):
    vehiculo = Vehiculo.query.get_or_404(placa)
    try:
        db.session.delete(vehiculo)
        db.session.commit()
        flash('Vehículo eliminado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar vehículo: {str(e)}', 'danger')
    return redirect(url_for('vehiculos'))

# Rutas de Espacios
@app.route('/espacios', methods=['GET', 'POST'])
@login_required
def espacios():
    if request.method == 'POST':
        try:
            espacio = Espacio(estado='libre')
            db.session.add(espacio)
            db.session.commit()
            flash('Espacio creado exitosamente', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear espacio: {str(e)}', 'danger')
        return redirect(url_for('espacios'))
    
    espacios_list = Espacio.query.all()
    return render_template('espacios.html', espacios=espacios_list)

# Rutas de Registros
@app.route('/registros')
@login_required
def registros():
    registros_list = RegistroEstacionamiento.query.order_by(RegistroEstacionamiento.hora_ingreso.desc()).all()
    return render_template('registros.html', registros=registros_list)

# Registrar Entrada
@app.route('/registrar_entrada', methods=['GET', 'POST'])
@login_required
def registrar_entrada():
    form = RegistroEntradaForm()
    form.placa.choices = [(v.placa, f"{v.placa} - {v.tipo_vehiculo}") 
                          for v in Vehiculo.query.all()]
    
    if form.validate_on_submit():
        espacio, error = asignar_espacio()
        if error:
            flash(error, 'danger')
        else:
            try:
                registro = RegistroEstacionamiento(placa=form.placa.data,
                                                  id_espacio=espacio.id_espacio,
                                                  hora_ingreso=datetime.now())
                db.session.add(registro)
                db.session.commit()
                flash(f'Entrada registrada exitosamente. Espacio asignado: #{espacio.id_espacio}', 'success')
                return redirect(url_for('registros'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error al registrar entrada: {str(e)}', 'danger')
    
    return render_template('registrar_entrada.html', form=form)

# Registrar Salida
@app.route('/registrar_salida', methods=['GET', 'POST'])
@login_required
def registrar_salida():
    form = RegistroSalidaForm()
    registros_activos = RegistroEstacionamiento.query.filter_by(hora_salida=None).all()
    form.id_registro.choices = [(r.id_registro, f"Placa: {r.placa} - Espacio: {r.id_espacio}") 
                                 for r in registros_activos]
    
    if form.validate_on_submit():
        try:
            registro = RegistroEstacionamiento.query.get(form.id_registro.data)
            if registro.monto_pagado is not None:
                flash('Este pago ya fue registrado anteriormente', 'warning')
            else:
                registro.hora_salida = datetime.now()
                tarifa, error = determinar_importe(registro)
                if error:
                    flash(error, 'danger')
                else:
                    registro.monto_pagado = tarifa
                    espacio = Espacio.query.get(registro.id_espacio)
                    espacio.estado = 'libre'
                    db.session.commit()
                    flash(f'Salida registrada exitosamente. Monto a pagar: ${tarifa:.2f}', 'success')
                    return redirect(url_for('registros'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar salida: {str(e)}', 'danger')
    
    return render_template('registrar_salida.html', form=form, registros=registros_activos)

# Comando para inicializar la base de datos
@app.cli.command()
def init_db():
    """Inicializar la base de datos."""
    db.create_all()
    print('Base de datos inicializada!')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Base de datos verificada/creada correctamente")
    app.run(debug=True)