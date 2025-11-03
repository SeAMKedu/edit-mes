"""
API for the manufacturing orders.

"""
from fastapi import APIRouter, HTTPException
import sqlmodel

from config import config
from database.db_config import SessionDep
from database.db_models import MfgOrder, MfgOrderCreate, MfgOrderPublic, MfgOrderUpdate
from utils import dateutils, manufacturing

router = APIRouter(prefix="/api/mfg", tags=["Manufacturing Orders"])


@router.post("/", response_model=MfgOrderPublic)
def create_order(order: MfgOrderCreate, session: SessionDep):
    """Create a new manufacturing order."""
    # Check if a manufacturing order with the same name already exists.
    statement = sqlmodel.select(MfgOrder).where(MfgOrder.name == order.name)
    db_order = session.exec(statement).first()
    if db_order:
        error = f"Manufacturing order with name '{order.name}' already exists"
        raise HTTPException(400, detail=error)
    # Set the values of the fields.
    new_order = MfgOrder.model_validate(order)
    new_order.created_at = dateutils.get_timestamp()
    if order.product == config.products.support.name:
        new_order.steps_todo = config.products.support.workcycle.steps
        new_order.workcycle = config.products.support.workcycle.name
    elif order.product == config.products.phone.name:
        new_order.steps_todo = config.products.phone.workcycle.steps
        new_order.workcycle = config.products.phone.workcycle.name
    # Write new manufacturing order into the database.
    session.add(new_order)
    session.commit()
    session.refresh(new_order)
    return new_order


@router.get("/")
def read_all_orders(session: SessionDep):
    """Get all manufacturing orders from the database."""
    statement = sqlmodel.select(MfgOrder)
    orders = session.exec(statement).all()
    return orders


@router.get("/{order_id}", response_model=MfgOrderPublic)
def read_order(order_id: int, session: SessionDep):
    """Get a single manufacturing order from the database."""
    order = session.get(MfgOrder, order_id)
    if not order:
        error = f"Manufacturing order ID={order_id} not found"
        raise HTTPException(status_code=404, detail=error)
    return order


@router.patch("/{order_id}", response_model=MfgOrderPublic)
def update_order(order_id: int, order_update: MfgOrderUpdate, session: SessionDep):
    """Update the manufacturing order."""
    order = session.get(MfgOrder, order_id)
    if not order:
        error = f"Manufacturing order ID={order_id} not found"
        raise HTTPException(status_code=404, detail=error)
    # Set status and timestamp.
    if order_update.status:
        # Manufacturing order was started.
        if order_update.status == config.mfg_order.status.running:
            order.started_at = dateutils.get_timestamp()
            order.status = config.mfg_order.status.running
            manufacturing.start(order)
        # Manufacturing order was finished.
        elif order_update.status == config.mfg_order.status.finished:
            order.finished_at = dateutils.get_timestamp()
            order.status = config.mfg_order.status.finished
        # Manufacturing order had an error.
        elif order_update.status == config.mfg_order.status.error:
            order.finished_at = dateutils.get_timestamp()
            order.status = config.mfg_order.status.error
    # Check the value of steps_done.
    if order_update.steps_done:
        if order_update.steps_done > order.steps_todo:
            error = "steps_done > steps_todo"
            raise HTTPException(status_code=404, detail=error)
        order.steps_done = order_update.steps_done
    # Check the value of qty_done.
    if order_update.qty_done:
        if order_update.qty_done > order.qty_todo:
            error = "qty_done > qty_todo"
            raise HTTPException(status_code=404, detail=error)
        order.qty_done = order_update.qty_done
    # Update the database record.
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@router.delete("/{order_id}")
def delete_order(order_id: int, session: SessionDep):
    """Delete a manufacturing order from the database."""
    order = session.get(MfgOrder, order_id)
    if not order:
        detail = f"Manufacturing order ID={order_id} not found"
        raise HTTPException(status_code=404, detail=detail)
    session.delete(order)
    session.commit()
    return {"detail": f"Manufacturing order '{order.name}' deleted"}
