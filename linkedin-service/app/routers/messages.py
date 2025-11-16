from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import MessageSend, MessageResponse
from app.models import Prospect, Message, LinkedInSession, OutreachHistory, OutreachStatus
from app.automation.linkedin import get_linkedin_bot
from loguru import logger
from datetime import datetime
from typing import List

router = APIRouter(prefix="/messages", tags=["Messages"])


def check_message_rate_limits(db: Session) -> tuple[bool, str]:
    """Check if rate limits allow more messages"""
    session = db.query(LinkedInSession).filter(
        LinkedInSession.is_active == True
    ).first()

    if not session:
        return False, "No active LinkedIn session"

    from app.config import get_settings
    settings = get_settings()

    if session.messages_today >= settings.max_messages_per_day:
        return False, f"Daily message limit reached ({settings.max_messages_per_day})"

    return True, ""


@router.post("/send", response_model=MessageResponse)
async def send_message(
    message_data: MessageSend,
    db: Session = Depends(get_db)
):
    """
    Send a message to a connected prospect
    """
    try:
        # Check rate limits
        can_send, error_msg = check_message_rate_limits(db)
        if not can_send:
            raise HTTPException(status_code=429, detail=error_msg)

        # Get prospect
        prospect = db.query(Prospect).filter(
            Prospect.id == message_data.prospect_id
        ).first()

        if not prospect:
            raise HTTPException(status_code=404, detail="Prospect not found")

        if not prospect.is_connected:
            raise HTTPException(
                status_code=400,
                detail="Cannot send message - not connected to this prospect yet"
            )

        # Send message via LinkedIn bot
        bot = get_linkedin_bot()
        if not bot.is_logged_in:
            raise HTTPException(status_code=401, detail="Not logged in to LinkedIn")

        result = await bot.send_message(
            prospect.linkedin_url,
            message_data.content
        )

        # Save message to database
        message = Message(
            prospect_id=prospect.id,
            direction="sent",
            content=message_data.content,
            sent_at=datetime.utcnow()
        )
        db.add(message)

        # Create outreach history record
        outreach = OutreachHistory(
            prospect_id=prospect.id,
            campaign_id=message_data.campaign_id,
            action_type="message",
            status=OutreachStatus.SENT if result["success"] else OutreachStatus.FAILED,
            message_content=message_data.content,
            success=result["success"],
            error_message=result.get("error"),
            executed_at=datetime.utcnow(),
            metadata=result
        )
        db.add(outreach)

        # Update prospect and session
        if result["success"]:
            prospect.last_contacted = datetime.utcnow()

            session = db.query(LinkedInSession).filter(
                LinkedInSession.is_active == True
            ).first()
            if session:
                session.messages_today += 1
                session.last_activity = datetime.utcnow()

        db.commit()

        logger.info(f"Message {'sent' if result['success'] else 'failed'} to {prospect.full_name}")

        return MessageResponse(
            message="Message sent successfully" if result["success"] else "Message sending failed",
            success=result["success"],
            data=result
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Message send error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/inbox")
async def get_inbox(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get recent messages from inbox
    Note: This is a placeholder - actual implementation would scrape LinkedIn inbox
    """
    messages = db.query(Message).order_by(
        Message.created_at.desc()
    ).offset(skip).limit(limit).all()

    return messages


@router.get("/conversation/{prospect_id}")
async def get_conversation(
    prospect_id: int,
    db: Session = Depends(get_db)
):
    """
    Get full conversation history with a prospect
    """
    prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()

    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")

    messages = db.query(Message).filter(
        Message.prospect_id == prospect_id
    ).order_by(Message.created_at.asc()).all()

    return {
        "prospect": {
            "id": prospect.id,
            "name": prospect.full_name,
            "linkedin_url": prospect.linkedin_url,
            "is_connected": prospect.is_connected
        },
        "messages": messages
    }
