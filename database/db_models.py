from enum import Enum
from typing import Any, Optional

from pydantic import field_serializer
from sqlmodel import SQLModel, Field

from config import config


class ProductName(str, Enum):
    """Valid names of the products."""
    support = config.products.support.name
    phone = config.products.phone.name


class MfgOrder(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    status: str = Field(default=config.mfg_order.status.pending)
    created_at: str = ""
    started_at: str = ""
    finished_at: str = ""
    product: ProductName
    partnum: int
    params: str
    qty_done: int = 0
    qty_todo: int
    steps_done: int = 0
    steps_todo: int = 0
    workcycle: str = ""

    @field_serializer("product")
    def serialize_product_name(self, value: Any) -> Any:
        if isinstance(value, ProductName):
            return value.value
        else:
            return value


class MfgOrderCreate(SQLModel):
    name: str = Field(index=True, regex="MO-[0-9][0-9][0-9][0-9][0-9][0-9]")
    product: str
    partnum: int
    params: str
    qty_todo: int


class MfgOrderUpdate(SQLModel):
    status: Optional[str] = None
    steps_done: Optional[int] = None
    qty_done: Optional[int] = None


class MfgOrderPublic(SQLModel):
    id: int
    name: str
    status: str
    created_at: str
    started_at: str
    finished_at: str
    product: str
    partnum: int
    params: str
    qty_done: int
    qty_todo: int
    steps_done: int
    steps_todo: int
    workcycle: str
