# Backend - Extracción de datos a partir de API pública y persistida en archivo

## Arquitectura:
La aplicación es un API construída con FastAPI que expone los endpoints necesarios para interactuar con el sistema: 
- POST /api/v1/cargar_data_url (se envía la URL a cargar)

## Ejecución local:

Se recomienda primero la creación de un entorno virtual.

python -m venv env

Activar el entorno virtual:

.\env\Scripts\activate

Instalar las dependencias:

pip install .

Ejecutar el Api:

python .\src\api_handler.py  

## Para ejecutar con Docker:

docker build -t api_a_archivo .

docker run --rm -p 8000:8000 -v ${PWD}\temp:/app/temp api_a_archivo
