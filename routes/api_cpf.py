"""
API for the simulation model of the Festo Cell Phone Factory

"""
from fastapi import APIRouter

router = APIRouter(prefix="/api/cpf", tags=["Cell Phone Factory"])
