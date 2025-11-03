import json
import socket

import requests

import config
from database.db_models import MfgOrder, MfgOrderUpdate
from models import MfgOrderStatus, Sim2MesMessage
from utils import socket_client

API_MFG = "http://127.0.0.1:8000/api/mfg"


def run():
    """Run a server socket that receives messages from the simulation models."""
    mes_host = config.config.sockets.mes.host
    mes_port = config.config.sockets.mes.port

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((mes_host, mes_port))
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.setblocking(False)
    server.listen(2)
    print(f"INFO:     Server socket running on {mes_host}:{mes_port}")

    while True:
        try:
            if config.stop_server_socket:
                print(f"INFO:     Closing server socket")
                break
            connection, _ = server.accept()
            data = connection.recv(1024)
            datastr = data.decode()
            message = json.loads(datastr)
            msg = Sim2MesMessage(**message)

            if msg.order_id == 0:
                continue

            # Handle the error in manufacturing.
            if msg.result == False:
                body = MfgOrderUpdate(status=MfgOrderStatus.error.value).model_dump()
                requests.patch(f"{API_MFG}/{msg.order_id}", json=body)
                continue

            # The step of the workcycle is complete.
            body = MfgOrderUpdate(steps_done=msg.step_num).model_dump()
            response = requests.patch(f"{API_MFG}/{msg.order_id}", json=body)
            record = MfgOrder(**response.json())
            
            next_step = str(msg.step_num + 1)

            # The product is manufactured.
            if record.steps_done == record.steps_todo:
                next_step = "1"
                qty_done = record.qty_done + 1
                body = MfgOrderUpdate(qty_done=qty_done).model_dump()
                response = requests.patch(f"{API_MFG}/{record.id}", json=body)
                record = MfgOrder(**response.json())
            
            # All products are manufactured.
            if record.qty_done == record.qty_todo:
                body = MfgOrderUpdate(status=MfgOrderStatus.finished.value).model_dump()
                requests.patch(f"{API_MFG}/{record.id}", json=body)
                config.running_workcycle = {}
                continue
            
            # Send the next step of the workcycle.
            if record.workcycle == config.config.products.phone.workcycle.name:
                host = config.config.sockets.plant_sim.host
                port = config.config.sockets.plant_sim.port
            elif record.workcycle == config.config.products.support.workcycle.name:
                host = config.config.sockets.visual_comp.host
                port = config.config.sockets.visual_comp.port
            step = config.running_workcycle[next_step]
            socket_client.send_message(host, port, step)

        except socket.error:
            pass

    server.close()
    print(f"INFO:     Server socket closed")
