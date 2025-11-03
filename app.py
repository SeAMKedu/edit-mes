from contextlib import asynccontextmanager
from threading import Thread

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import config
from database import db_config
from routes import api_cpf, api_fea, api_fms, api_mfg, home, website
from utils import socket_server

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Define startup an shutdown logic."""
    db_config.create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

app.mount(path="/static", app=StaticFiles(directory="static"), name="static")

app.include_router(api_cpf.router)
app.include_router(api_fea.router)
app.include_router(api_fms.router)
app.include_router(api_mfg.router)
app.include_router(home.router)
app.include_router(website.router)


if __name__ == "__main__":
    thread = Thread(target=socket_server.run)
    thread.start()
    uvicorn.run(app)
    config.stop_server_socket = True
    thread.join()
