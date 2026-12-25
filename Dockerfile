# Imagen de Python 3.14 en su versión slim para reducir el tamaño de la imagen
FROM python:3.14-slim

# Evitar que se guarden archivos .pyc en el contenedor
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Dependencias necesarias para la aplicación
RUN apt-get update \ 
    && apt-get install -y default-libmysqlclient-dev pkg-config gcc \
    && rm -rf /var/lib/apt/lists/*

# Crear un directorio de trabajo dentro del contenedor
WORKDIR /app

# Copia requerimientos e instalar dependencias
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo el código del proyecto al contenedor
COPY . /app/