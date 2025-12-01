import os

# Detectar si estamos en local o producción
if os.environ.get('PYTHONANYWHERE_DOMAIN'):
    # Configuración para PythonAnywhere
    DB_USER = 'keila'  # Lo pondremos después
    DB_PASSWORD = 'proyecto'  # Lo pondremos después
    DB_HOST = 'keila.mysql.pythonanywhere-services.com'
    DB_NAME = 'keila$parking_db'
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}'
else:
    # Configuración local (XAMPP)
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost/parking_db'