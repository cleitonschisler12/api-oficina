from fastapi import FastAPI, Query, HTTPException
import database as db
from pydantic import BaseModel, Field, field_validator
import sqlite3
from routers.clientes import router as clientes_router
from routers.veiculos import router as veiculos_router

app = FastAPI()
app.include_router(clientes_router)
app.include_router(veiculos_router)

db.criar_banco()