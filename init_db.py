import mysql.connector
from config import SQLALCHEMY_DATABASE_URI
import re

# Extraer credenciales de la URI (mysql+pymysql://user:pass@host/db)
match = re.match(r"mysql\+pymysql://(.+?):(.+?)@(.+?)/(.+)", SQLALCHEMY_DATABASE_URI)
if not match:
    raise ValueError("No se pudo parsear la URI de la base de datos")

DB_USER, DB_PASSWORD, DB_HOST, DB_NAME = match.groups()

conn = mysql.connector.connect(
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    database=DB_NAME
)

cursor = conn.cursor()

sql_script = """
CREATE TABLE usuario (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE cliente (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    identificacion VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE vehiculo (
    placa VARCHAR(20) PRIMARY KEY,
    tipo_vehiculo VARCHAR(20) NOT NULL,
    id_cliente INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE espacio (
    id_espacio INT AUTO_INCREMENT PRIMARY KEY,
    estado VARCHAR(20) NOT NULL DEFAULT 'libre',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE registro_estacionamiento (
    id_registro INT AUTO_INCREMENT PRIMARY KEY,
    placa VARCHAR(20) NOT NULL,
    id_espacio INT NOT NULL,
    hora_ingreso DATETIME NOT NULL,
    hora_salida DATETIME NULL,
    monto_pagado FLOAT NULL,
    FOREIGN KEY (placa) REFERENCES vehiculo(placa) ON DELETE CASCADE,
    FOREIGN KEY (id_espacio) REFERENCES espacio(id_espacio) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO espacio (estado) VALUES 
('libre'), ('libre'), ('libre'), ('libre'), ('libre'),
('libre'), ('libre'), ('libre'), ('libre'), ('libre');
"""

for command in sql_script.split(";"):
    if command.strip():
        cursor.execute(command)

conn.commit()
cursor.close()
conn.close()

print("Base de datos inicializada correctamente.")
