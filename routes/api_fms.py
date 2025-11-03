"""
API for the simulation models of the Fastems FMS cell.

"""
from fastapi import APIRouter, HTTPException

import models
from config import config
from utils import socket_client

router = APIRouter(prefix="/api/fms", tags=["Flexible Manufacturing System"])


@router.post("/", response_model=models.Sim2MesMessage)
def run_subprogram(message: models.Mes2SimMessage):
    """Run the subprogram of the selected FMS device."""
    response = socket_client.send_message(
        host=config.sockets.visual_comp.host,
        port=config.sockets.visual_comp.port,
        message=message,
        recv_response=True,
    )
    if response and response.result == False:
        raise HTTPException(status_code=404, detail=response.message)
    return response


@router.get("/", response_model=models.Sim2MesMessage)
def get_shelf_inventory():
    """Get the inventory of the FMS cell's storage shelf."""
    response = socket_client.send_message(
        host=config.sockets.visual_comp.host,
        port=config.sockets.visual_comp.port,
        message=models.Mes2SimMessage(
            device="controller",
            subprg="getInventory",
        ),
        recv_response=True,
    )
    if response and response.result == False:
        raise HTTPException(status_code=404, detail=response.message)
    return response
