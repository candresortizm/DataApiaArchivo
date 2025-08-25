import uvicorn
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from extractor.extractor import load_web_data, DataURL

app = FastAPI(title="DataExtractor",docs_url="/api/v1/docs", redoc_url=None)

v1_router = APIRouter(prefix="/api/v1")

origins = [
    "http://localhost:8000",
    "http://localhost:5000", #Para el consumo desde el proyecto frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Ruta para el healthcheck
@v1_router.get("/")
def root():
    return {
        "message": "Extractor de datos de API",
        "status": "running",
        "endpoints": [
            "/ejecutar_consulta/{nombre}",
            "/ver_tablas",
            "/cargar_data_url"
        ]
    }

#Método para enviar una URL para cargar
# Parámetros: 
# - url: URL de la API pública (sin APIKEY)
# - nombre: Un nombre para la tabla que se va a crear
# - ruta_lista: (opcional) si lo que retorna la URL no es una lista, especificar en este parámetro la ruta de dónde está la lista dentro de la respuesta.
@v1_router.post("/cargar_data_url")
def cargar_pagina(item: DataURL):
    try:
        response = load_web_data(item)
        return response
    except ValueError as err:
        raise HTTPException(status_code=400, detail="Ocurrió una excepción. Si la API no responde con un listado,"
                                                    +" especifica la ruta de la lista en el parámetro 'ruta_lista' (si es más de un nivel, usa '/').")
    except Exception as err:
        raise HTTPException(status_code=400, detail=f"Ocurrió una excepción {err=}, {type(err)=}")
    
app.include_router(v1_router)

if __name__ == "__main__":
    # Run this as a server directly.
    port = 8000
    print(f"Running the FastAPI server on port {port}.")
    uvicorn.run("api_handler:app", host="0.0.0.0", port=port)
