from fastapi import FastAPI
from pydantic import BaseModel
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

app = FastAPI()

system_prompt = "Extrae los datos del prospecto a partir del mensaje del usuario."

class Prospecto(BaseModel):
    nombre: str
    pueblo: str
    es_dueno: bool
    costo_luz: float


@app.post("/cliente-calificar")
def calificar(mensaje: str):

    client = Groq(api_key=api_key)

    respuesta_groq = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": mensaje}
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "prospecto",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "nombre": {"type": "string"},
                        "pueblo": {"type": "string"},
                        "es_dueno": {"type": "boolean"},
                        "costo_luz": {"type": "number"}
                    },
                    "required": ["nombre", "pueblo", "es_dueno", "costo_luz"],
                    "additionalProperties": False
                }
            }
        },
        model="openai/gpt-oss-20b"
    )

    texto_json = respuesta_groq.choices[0].message.content

    try:
        prospecto = Prospecto.model_validate_json(texto_json)
    except:
        return {"error": "no pude entender el mensaje"}

    if prospecto.es_dueno and prospecto.costo_luz > 100:
        return {"resultado": "cualifica", "nombre": prospecto.nombre}
    else:
        return {"resultado": "no cualifica", "nombre": prospecto.nombre}