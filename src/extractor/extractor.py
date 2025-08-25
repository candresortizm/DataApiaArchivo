import json
import os
from pathlib import Path
from pydantic import BaseModel
import sqlite3
import pandas as pd
import requests
from typing import List, Optional

# APIS de ejemplo:
# https://api.sampleapis.com/simpsons/characters
# https://api.sampleapis.com/futurama/characters
# https://www.fruityvice.com/api/fruit/all
# https://api.disneyapi.dev/character/all (especificar ruta_lista = "data")

class DataURL(BaseModel):
    url: str
    nombre: str
    ruta_lista: Optional[str] = None


#Cargar los datos del API en la Base de datos
def _get_temp_dir() -> Path:
    """Return a writable temp directory, creating it if missing.

    Priority order:
    1) ENV TEMP_DIR
    2) ./temp alongside the running code
    In Docker, this will be /app/temp when TEMP_DIR is set in the image.
    """
    env_dir = os.getenv("TEMP_DIR")
    if env_dir:
        temp_path = Path(env_dir)
    else:
        base_dir = Path(__file__).resolve().parents[1]
        temp_path = base_dir / "temp"
    temp_path.mkdir(parents=True, exist_ok=True)
    return temp_path


def load_web_data(data_url: DataURL):
    try:
        response = requests.get(data_url.url)
        if response.status_code == 200:
            data = response.json()
            if data_url.ruta_lista != None:
                ruta = data_url.ruta_lista.split("/")
                for i in ruta:
                    data = data[i]
            df = pd.DataFrame(data)
            
            dict_checks = df.transform(lambda x: x.apply(type).eq(dict)).all()
            dict_cols = dict_checks[dict_checks==True].index.to_list()
            list_checks = df.transform(lambda x: x.apply(type).eq(list)).all()
            list_cols = list_checks[list_checks==True].index.to_list()
            final = df.copy()

            #Si contiene campos de tipo diccionario entonces crea una columna con cada una de las llaves del diccionario
            for col in dict_cols:
                col_df = df[col].apply(pd.Series).add_prefix(col+'_')
                final = pd.concat([final.drop([col], axis=1), col_df], axis=1)            
            
            #Si contiene lista, se convierte para ser guardada completa en un campo de la BD
            for col in list_cols:
                final[col] = final[col].apply(lambda x: json.dumps(x))
          
            temp_dir = _get_temp_dir()
            output_path = temp_dir / f"{data_url.nombre}.csv"
            df.to_csv(output_path, index=False)
            return f"Se guardó la información en la tabla {data_url.nombre} correctamente"
    except ValueError as err:
        print(f"Unexpected {err=}, {type(err)=}")
        raise
    except Exception as err:
        print(f"Unexpected {err=}, {type(err)=}")
        raise


