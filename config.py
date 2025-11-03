import os
import pathlib

import attrs
import cattrs
import yaml

# Path definitions
CWD = pathlib.Path(__file__).parent
PATH_FEA_CSV = os.path.join(CWD, "utils", "csv")
PATH_FEA_PNG = os.path.join(CWD, "support", "support.png")
PATH_FEA_NPZ = os.path.join(CWD, "support", "support.npz")
PATH_NC_PROG = os.path.join(CWD, "support", "O5900")

stop_server_socket = False
running_workcycle = {}

# Database
@attrs.define
class Database:
    url: str
    connect_args: dict


# Flexible Manufactiring System
@attrs.define
class FMSCraneSubprogram:
    from_lstat: str
    from_mcent: str
    from_pbank: str
    from_shelf: str
    to_lstat: str
    to_mcent: str
    to_pbank: str
    to_shelf: str

@attrs.define
class FMSCrane:
    name: str
    abbr: str
    subprg: FMSCraneSubprogram

@attrs.define
class FMSLoadingStationPubprogram:
    carrier_in: str
    carrier_out: str
    rotate_cw: str
    rotate_ccw: str

@attrs.define
class FMSLoadingStation:
    name: str
    abbr: str
    subprg: FMSLoadingStationPubprogram

@attrs.define
class FMSMachiningCenterPubprogram:
    doors_close: str
    doors_open: str
    rotate_cw: str
    rotate_ccw: str
    machine_part: str

@attrs.define
class FMSMachiningCenter:
    name: str
    abbr: str
    subprg: FMSMachiningCenterPubprogram

@attrs.define
class FMSRobotSubprogram:
    from_epallet: str
    from_mpallet: str
    from_mvision: str
    to_epallet: str
    to_mpallet: str
    to_mvision: str

@attrs.define
class FMSRobot:
    name: str
    abbr: str
    subprg: FMSRobotSubprogram

@attrs.define
class FMS:
    crane: FMSCrane
    lstat: FMSLoadingStation
    mcent: FMSMachiningCenter
    robot: FMSRobot


# NC Program
@attrs.define
class NCProgram:
    dist_to_edge: int
    mcx_file: str
    program_num: str
    tool_def: str
    tool_radius: int


# Orders
@attrs.define
class OrderStatus:
    pending: str
    queued: str
    running: str
    finished: str
    error: str

@attrs.define
class Order:
    status: OrderStatus


# Products
@attrs.define
class Workcycle:
    name: str
    steps: int

@attrs.define
class Product:
    name: str
    workcycle: Workcycle

@attrs.define
class Products:
    phone: Product
    support: Product


# Socket config
@attrs.define
class SocketAddr:
    host: str
    port: int

@attrs.define
class SocketConfig:
    mes: SocketAddr
    plant_sim: SocketAddr
    visual_comp: SocketAddr


# Configurations
@attrs.define
class Config:
    database: Database
    fms: FMS
    nc_prg: NCProgram
    mfg_order: Order
    products: Products
    sockets: SocketConfig


filepath = os.path.join(pathlib.Path(__file__).parent, "config.yaml")

with open(filepath, "r") as file:
    data = yaml.safe_load(file)
    config = cattrs.structure(data, Config)
