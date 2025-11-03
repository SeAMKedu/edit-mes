import config
from database import db_models
from models import Mes2SimMessage
from utils import socket_client


def get_fms_workcycle(order_id: int) -> dict[str, Mes2SimMessage]:
    # FMS devices.
    crane = config.config.fms.crane
    lstat = config.config.fms.lstat
    mcent = config.config.fms.mcent
    robot = config.config.fms.robot

    workcycle_steps = [
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.from_epallet),
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.to_mpallet),
        Mes2SimMessage(device=lstat.abbr, subprg=lstat.subprg.rotate_ccw),
        Mes2SimMessage(device=lstat.abbr, subprg=lstat.subprg.carrier_in),
        Mes2SimMessage(device=crane.abbr, subprg=crane.subprg.from_lstat),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.doors_open),
        Mes2SimMessage(device=crane.abbr, subprg=crane.subprg.to_mcent),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.doors_close),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.rotate_ccw),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.machine_part),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.rotate_cw),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.doors_open),
        Mes2SimMessage(device=crane.abbr, subprg=crane.subprg.from_mcent),
        Mes2SimMessage(device=mcent.abbr, subprg=mcent.subprg.doors_close),
        Mes2SimMessage(device=crane.abbr, subprg=crane.subprg.to_lstat),
        Mes2SimMessage(device=lstat.abbr, subprg=lstat.subprg.rotate_cw),
        Mes2SimMessage(device=lstat.abbr, subprg=lstat.subprg.carrier_out),
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.from_mpallet),
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.to_mvision),
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.from_mvision),
        Mes2SimMessage(device=robot.abbr, subprg=robot.subprg.to_epallet),
    ]

    workcycle = {}

    for i in range(len(workcycle_steps)):
        step_num = i + 1
        step = workcycle_steps[i]
        step.order_id = order_id
        step.step_num = step_num
        workcycle[str(step_num)] = step

    return workcycle


def start(order: db_models.MfgOrder):
    if not order.id:
        return
    if order.workcycle == config.config.products.support.workcycle.name:
        config.running_workcycle = get_fms_workcycle(order.id)
        first_step = config.running_workcycle["1"]
        socket_client.send_message(
            host=config.config.sockets.visual_comp.host,
            port=config.config.sockets.visual_comp.port,
            message=first_step,
        )
