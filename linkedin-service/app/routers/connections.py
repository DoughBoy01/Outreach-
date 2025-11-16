from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    ConnectionRequestCreate,
    ConnectionRequestBulk,
    OutreachHistoryResponse,
    MessageResponse
)
from app.models import (
    Prospect,
    OutreachHistory,
    LinkedInSession,
    MessageTemplate,
    OutreachStatus
)
from app.automation.linkedin import get_linkedin_bot
from loguru import logger
from datetime import datetime, timedelta
from typing import List
import asyncio

router = APIRouter(prefix="/connections", tags=["Connections"])


def check_rate_limits(db: Session) -> tuple[bool, str]:
    """Check if rate limits allow more connection requests"""
    session = db.query(LinkedInSession).filter(
        LinkedInSession.is_active == True
    ).first()

    if not session:
        return False, "No active LinkedIn session"

    # Reset counters if it's a new day
    now = datetime.utcnow()
    if (now - session.last_reset).days >= 1:
        session.connections_today = 0
        session.messages_today = 0
        session.profile_views_today = 0
        session.last_reset = now
        db.commit()

    from app.config import get_settings
    settings = get_settings()

    if session.connections_today >= settings.max_connections_per_day:
        return False, f"Daily connection limit reached ({settings.max_connections_per_day})"

    return True, ""


async def send_connection_with_template(
    prospect: Prospect,
    template_id: int,
    campaign_id: int,
    db: Session
):
    """Helper function to send connection request with template"""
    try:
        # Get template
        template = db.query(MessageTemplate).filter(
            MessageTemplate.id == template_id
        ).first()

        if not template:
            return {"success": False, "error": "Template not found"}

        # Personalize message
        message = template.content.format(
            first_name=prospect.first_name or "",
            last_name=prospect.last_name or "",
            full_name=prospect.full_name or "",
            company=prospect.company or "",
            title=prospect.title or "",
            location=prospect.location or ""
        )

        # Send connection request
        bot = get_linkedin_bot()
        result = await bot.send_connection_request(
            prospect.linkedin_url,
            message
        )

        return result

    except Exception as e:
        logger.error(f"Error in send_connection_with_template: {str(e)}")
        return {"success": False, "error": str(e)}


@router.post("/request", response_model=OutreachHistoryResponse)
async def send_connection_request(
    request: ConnectionRequestCreate,
    db: Session = Depends(get_db)
):
    """
    Send a connection request to a single prospect
    """
    try:
        # Check rate limits
        can_send, error_msg = check_rate_limits(db)
        if not can_send:
            raise HTTPException(status_code=429, detail=error_msg)

        # Get prospect
        prospect = db.query(Prospect).filter(
            Prospect.id == request.prospect_id
        ).first()

        if not prospect:
            raise HTTPException(status_code=404, detail="Prospect not found")

        if prospect.is_connected:
            raise HTTPException(status_code=400, detail="Already connected to this prospect")

        # Get message content
        message = request.message

        # If template ID provided, use template
        if request.template_id:
            template = db.query(MessageTemplate).filter(
                MessageTemplate.id == request.template_id
            ).first()

            if template:
                message = template.content.format(
                    first_name=prospect.first_name or "",
                    last_name=prospect.last_name or "",
                    full_name=prospect.full_name or "",
                    company=prospect.company or "",
                    title=prospect.title or "",
                    location=prospect.location or ""
                )

        # Send connection request
        bot = get_linkedin_bot()
        if not bot.is_logged_in:
            raise HTTPException(status_code=401, detail="Not logged in to LinkedIn")

        result = await bot.send_connection_request(
            prospect.linkedin_url,
            message
        )

        # Create outreach history record
        outreach = OutreachHistory(
            prospect_id=prospect.id,
            campaign_id=request.campaign_id,
            action_type="connection_request",
            status=OutreachStatus.SENT if result["success"] else OutreachStatus.FAILED,
            message_content=message,
            template_id=request.template_id,
            success=result["success"],
            error_message=result.get("error"),
            executed_at=datetime.utcnow(),
            metadata=result
        )
        db.add(outreach)

        # Update prospect
        if result["success"]:
            prospect.last_contacted = datetime.utcnow()

            # Update session counters
            session = db.query(LinkedInSession).filter(
                LinkedInSession.is_active == True
            ).first()
            if session:
                session.connections_today += 1
                session.last_activity = datetime.utcnow()

        db.commit()
        db.refresh(outreach)

        logger.info(f"Connection request {'sent' if result['success'] else 'failed'} to {prospect.full_name}")

        return outreach

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Connection request error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/request/bulk", response_model=MessageResponse)
async def send_bulk_connection_requests(
    request: ConnectionRequestBulk,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Send connection requests to multiple prospects (queued as background task)
    """
    try:
        # Validate prospects exist
        prospects = db.query(Prospect).filter(
            Prospect.id.in_(request.prospect_ids)
        ).all()

        if len(prospects) != len(request.prospect_ids):
            raise HTTPException(status_code=404, detail="One or more prospects not found")

        # Queue background task
        background_tasks.add_task(
            process_bulk_connections,
            request.prospect_ids,
            request.template_id,
            request.campaign_id,
            db
        )

        return MessageResponse(
            message=f"Queued {len(request.prospect_ids)} connection requests for processing",
            success=True,
            data={
                "queued_count": len(request.prospect_ids),
                "campaign_id": request.campaign_id
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bulk connection request error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def process_bulk_connections(
    prospect_ids: List[int],
    template_id: int,
    campaign_id: int,
    db: Session
):
    """Background task to process bulk connection requests"""
    from app.config import get_settings
    settings = get_settings()

    bot = get_linkedin_bot()

    for prospect_id in prospect_ids:
        try:
            # Check rate limits
            can_send, _ = check_rate_limits(db)
            if not can_send:
                logger.warning("Rate limit reached, stopping bulk processing")
                break

            # Get prospect
            prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()
            if not prospect or prospect.is_connected:
                continue

            # Send connection request
            result = await send_connection_with_template(
                prospect, template_id, campaign_id, db
            )

            # Create outreach history
            outreach = OutreachHistory(
                prospect_id=prospect.id,
                campaign_id=campaign_id,
                action_type="connection_request",
                status=OutreachStatus.SENT if result["success"] else OutreachStatus.FAILED,
                template_id=template_id,
                success=result["success"],
                error_message=result.get("error"),
                executed_at=datetime.utcnow(),
                metadata=result
            )
            db.add(outreach)

            if result["success"]:
                prospect.last_contacted = datetime.utcnow()

                # Update session counters
                session = db.query(LinkedInSession).filter(
                    LinkedInSession.is_active == True
                ).first()
                if session:
                    session.connections_today += 1
                    session.last_activity = datetime.utcnow()

            db.commit()

            # Human-like delay between requests
            await bot.human_delay()

        except Exception as e:
            logger.error(f"Error processing connection for prospect {prospect_id}: {str(e)}")
            continue


@router.get("/pending", response_model=List[OutreachHistoryResponse])
def get_pending_connections(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of pending connection requests
    """
    pending = db.query(OutreachHistory).filter(
        OutreachHistory.action_type == "connection_request",
        OutreachHistory.status.in_([OutreachStatus.PENDING, OutreachStatus.SENT])
    ).offset(skip).limit(limit).all()

    return pending


@router.get("/accepted", response_model=List[OutreachHistoryResponse])
def get_accepted_connections(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of accepted connection requests
    """
    accepted = db.query(OutreachHistory).filter(
        OutreachHistory.action_type == "connection_request",
        OutreachHistory.status == OutreachStatus.ACCEPTED
    ).offset(skip).limit(limit).all()

    return accepted


@router.get("/history/{prospect_id}", response_model=List[OutreachHistoryResponse])
def get_prospect_history(
    prospect_id: int,
    db: Session = Depends(get_db)
):
    """
    Get outreach history for a specific prospect
    """
    history = db.query(OutreachHistory).filter(
        OutreachHistory.prospect_id == prospect_id
    ).order_by(OutreachHistory.created_at.desc()).all()

    return history
