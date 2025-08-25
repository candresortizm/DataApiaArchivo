# Usar Python 3.11 como base
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de dependencias
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY src/ ./src/

# Crear directorios requeridos en runtime
RUN mkdir -p /app/data /app/temp

# Agregar el directorio src al PYTHONPATH
ENV PYTHONPATH=/app/src

# Exponer puerto
EXPOSE 8000

# Variables de entorno
ENV TEMP_DIR=/app/temp

# Comando para ejecutar la aplicación
CMD ["python", "-m", "uvicorn", "api_handler:app", "--host", "0.0.0.0", "--port", "8000"]

