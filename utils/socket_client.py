import json
import socket
from typing import Union

import models


def send_message(
        host: str, 
        port: int, 
        message: models.Mes2SimMessage, 
        recv_response: bool = False
    ) -> Union[models.Sim2MesMessage, None]:
    """Send a socket message to the simulation model."""
    response = None
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    errnum = client.connect_ex((host, port))
    if errnum == 0:
        data_to_sim = json.dumps(message.model_dump()).encode()
        client.sendall(data_to_sim)
        
        if recv_response:
            response_bytes = client.recv(1024)
            response_str = response_bytes.decode()
            response_dict = json.loads(response_str)
            response = models.Sim2MesMessage(**response_dict)

        client.close()
    else:
        response = models.Sim2MesMessage(
            order_id=message.order_id,
            step_num=message.step_num,
            device=message.device,
            subprg=message.subprg,
            params=message.params,
            result=False,
            message=f"No connection to sim model. Socker error {errnum}"
        )
    return response
