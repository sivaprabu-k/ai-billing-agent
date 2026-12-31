from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    users,
    customers,
    invoices,
    payment,
    refund,
    dispute,
    notification,
    agent,
    human_approvals,
)


api_router = APIRouter(
    prefix="/api/v1",
)

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(customers.router)
api_router.include_router(invoices.router)
api_router.include_router(payment.router)
api_router.include_router(refund.router)
api_router.include_router(dispute.router)
api_router.include_router(notification.router)
api_router.include_router(agent.router)
api_router.include_router(human_approvals.router)
