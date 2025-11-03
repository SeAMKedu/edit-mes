from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from config import config


#-----------------------------------------------------------------------------
# Finite Element Analysis (FEA)
#-----------------------------------------------------------------------------
class FEAInput(BaseModel):
    """Input parameters of the finite element analysis."""
    d1: int = Field(description="Distance in millimeters", ge=50, le=120)
    d2: int = Field(description="Distance in millimeters", ge=50, le=120)
    d3: int = Field(description="Distance in millimeters", ge=50, le=120)
    f: int = Field(description="Force in Newtons", ge=10, le=1000)


class FEAOutput(FEAInput):
    """Output parameters of the finite element analysis."""
    area: float = Field(description="Area in meters squared")
    r1: float = Field(description="Radius in meters")
    r2: float = Field(description="Radius in meters")
    stress: float = Field(description="Maximum stress in 10e8 Pascals")
    coords: dict = Field(description="Coordinates for NC program")


#-----------------------------------------------------------------------------
# Manufacturing orders
#-----------------------------------------------------------------------------
class MfgOrderStatus(str, Enum):
    """Status of the manufacturing order."""
    pending = config.mfg_order.status.pending
    queued = config.mfg_order.status.queued
    running = config.mfg_order.status.running
    finished = config.mfg_order.status.finished
    error = config.mfg_order.status.error


#-----------------------------------------------------------------------------
# MES-SIM communications
#-----------------------------------------------------------------------------
class Mes2SimMessage(BaseModel):
    """Message from MES to simulation model."""
    order_id: int = 0
    step_num: int = 0
    device: str
    subprg: str
    params: dict = {}


class Sim2MesMessage(Mes2SimMessage):
    """Message from simulation model to MES."""
    result: bool
    message: str
