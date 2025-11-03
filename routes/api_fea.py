"""
API for the Finite Element Analysis.

"""
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

import models
import config
from utils import fea, gcode

router = APIRouter(prefix="/api/fea", tags=["Finite Element Analysis"])


@router.post("/", response_model=models.FEAOutput)
def optimize_support_geometry(fea_input: models.FEAInput):
    """Use the FEA to optimize the geomentry of the support."""
    nc_config = config.config.nc_prg
    fea_output = fea.optimize_geometry(fea_input)
    nc_program = gcode.NCProgram(
        program_num=nc_config.program_num,
        mcx_file=nc_config.mcx_file,
        tool_def=nc_config.tool_def,
        dist_to_edge=nc_config.dist_to_edge,
        tool_radius=nc_config.tool_radius,
        outfile=config.PATH_NC_PROG,
    )
    nc_program.write(
        d1=fea_input.d1,
        d2=fea_input.d2,
        d3=fea_input.d3,
        coordinates=fea_output.coords,
    )
    return fea_output


@router.get("/image", response_class=FileResponse)
def get_image_file():
    """Get the PNG image of the optimized support."""
    if not os.path.exists(config.PATH_FEA_PNG):
        raise HTTPException(status_code=500, detail="File not found")
    return FileResponse(config.PATH_FEA_PNG, media_type="image/png")


@router.get("/nc", response_class=FileResponse)
def get_nc_program_file():
    """Get the NC program of the support."""
    if not os.path.exists(config.PATH_NC_PROG):
        raise HTTPException(status_code=500, detail="File not found")
    return FileResponse(config.PATH_NC_PROG, media_type="application/octet-stream")


@router.get("/npz", response_class=FileResponse)
def get_npz_file():
    """Get the NPZ file."""
    if not os.path.exists(config.PATH_FEA_NPZ):
        raise HTTPException(status_code=500, detail="File not found")
    return FileResponse(config.PATH_FEA_NPZ, media_type="application/zip")
