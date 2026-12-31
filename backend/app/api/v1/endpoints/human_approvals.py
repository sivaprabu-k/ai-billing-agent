from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session
from app.api.dependencies import require_role
from app.db.database import get_db
from app.models import User
from app.schemas.human_approval import (
    HumanApprovalDecision,
    HumanApprovalResponse,
)
from app.services.human_approval_service import (
    get_approval_by_id,
    get_pending_approvals,
    process_approval_decision,
)
from app.services.agent_service import resume_agent_workflow
from app.utils.response import global_response_format


router = APIRouter(
    prefix="/human-approvals",
    tags=["Human Approvals"],
)


STAFF_ROLES = (
    "Admin",
    "Billing Staff",
    "Support Staff",
)


@router.get("/")
def get_pending_approvals_endpoint(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(*STAFF_ROLES)
    ),
):
    try:
        approvals = get_pending_approvals(
            db=db,
            skip=skip,
            limit=limit,
        )

        response_data = [
            HumanApprovalResponse.model_validate(
                approval
            ).model_dump(mode="json")
            for approval in approvals
        ]

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Pending approvals retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve pending approvals",
        )


@router.get("/{approval_id}")
def get_approval_by_id_endpoint(
    approval_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(*STAFF_ROLES)
    ),
):
    try:
        approval = get_approval_by_id(
            db=db,
            approval_id=approval_id,
        )

        if approval is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Approval request not found",
            )

        response_data = HumanApprovalResponse.model_validate(
            approval
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Approval retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve approval",
        )


@router.patch("/{approval_id}/decision")
def process_approval_decision_endpoint(
    approval_id: int,
    decision_data: HumanApprovalDecision,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        # Persist the reviewer's decision.
        approval = process_approval_decision(
            db=db,
            approval_id=approval_id,
            reviewer_id=current_user.id,
            reviewer_role=current_user.role.name,
            decision=decision_data.decision,
            reviewer_comment=decision_data.reviewer_comment,
        )

        if approval is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Approval request not found",
            )

        # Retrieve the workflow's thread ID.
        thread_id = approval.thread_id

        # Get the PostgreSQL checkpointer.
        checkpointer = http_request.app.state.checkpointer

        # Resume the paused Supervisor workflow.
        workflow_result = resume_agent_workflow(
            db=db,
            checkpointer=checkpointer,
            thread_id=thread_id,
            approval_id=approval.id,
        )

        # Prepare the response.
        response_data = {
            "approval": HumanApprovalResponse.model_validate(
                approval
            ).model_dump(mode="json"),
            "workflow": workflow_result,
        }

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message=(
                "Approval decision submitted and workflow resumed successfully"
            ),
        )

    except ValueError as exc:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_400_BAD_REQUEST,
            status_message=str(exc),
        )

    except Exception:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message=(
                "Approval decision was saved, but workflow resumption failed. "
                "Check the workflow checkpoint before attempting recovery."
            ),
        )
