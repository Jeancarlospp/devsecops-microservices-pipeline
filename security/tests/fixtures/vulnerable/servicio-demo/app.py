import base64
import pickle

from fastapi import FastAPI, Request

app = FastAPI()


@app.post("/borrador/restaurar")
async def restaurar_borrador(request: Request):
    datos = base64.b64decode(request.cookies.get("borrador", ""))
    borrador = pickle.loads(datos)
    return {"restaurado": True, "items": len(borrador.get("items", []))}
