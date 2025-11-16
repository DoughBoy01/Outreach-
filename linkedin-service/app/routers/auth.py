from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import LinkedInLogin, LinkedInSessionStatus, MessageResponse
from app.models import LinkedInSession
from app.automation.linkedin import get_linkedin_bot
from loguru import logger
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=MessageResponse)
async def login(credentials: LinkedInLogin, db: Session = Depends(get_db)):
    """
    Authenticate with LinkedIn and create a session
    """
    try:
        bot = get_linkedin_bot()

        # Start browser if not already started
        if not bot.browser:
            await bot.start_browser()

        # Attempt login
        success = await bot.login(credentials.email, credentials.password)

        if not success:
            raise HTTPException(status_code=401, detail="LinkedIn login failed")

        # Save session to database
        cookies = await bot.get_cookies()

        # Check if session exists
        session = db.query(LinkedInSession).filter(
            LinkedInSession.email == credentials.email
        ).first()

        if session:
            # Update existing session
            session.cookies = [dict(cookie) for cookie in cookies]
            session.is_active = True
            session.last_activity = datetime.utcnow()
        else:
            # Create new session
            session = LinkedInSession(
                email=credentials.email,
                cookies=[dict(cookie) for cookie in cookies],
                is_active=True,
                last_activity=datetime.utcnow()
            )
            db.add(session)

        db.commit()

        logger.info(f"Session created for {credentials.email}")

        return MessageResponse(
            message="Successfully logged in to LinkedIn",
            success=True,
            data={
                "email": credentials.email,
                "session_active": True
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")


@router.get("/status", response_model=LinkedInSessionStatus)
async def get_session_status(db: Session = Depends(get_db)):
    """
    Check current LinkedIn session status
    """
    try:
        bot = get_linkedin_bot()

        # Get active session from database
        session = db.query(LinkedInSession).filter(
            LinkedInSession.is_active == True
        ).first()

        if not session:
            return LinkedInSessionStatus(
                is_active=False,
                email=None,
                last_activity=None,
                connections_today=0,
                messages_today=0,
                profile_views_today=0,
                rate_limit_reset=None
            )

        return LinkedInSessionStatus(
            is_active=session.is_active and bot.is_logged_in,
            email=session.email,
            last_activity=session.last_activity,
            connections_today=session.connections_today,
            messages_today=session.messages_today,
            profile_views_today=session.profile_views_today,
            rate_limit_reset=session.last_reset
        )

    except Exception as e:
        logger.error(f"Status check error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/logout", response_model=MessageResponse)
async def logout(db: Session = Depends(get_db)):
    """
    Logout from LinkedIn and clear session
    """
    try:
        bot = get_linkedin_bot()

        # Close browser
        if bot.browser:
            await bot.close_browser()

        # Deactivate all sessions
        db.query(LinkedInSession).update({"is_active": False})
        db.commit()

        logger.info("Logged out successfully")

        return MessageResponse(
            message="Successfully logged out",
            success=True
        )

    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/restore-session", response_model=MessageResponse)
async def restore_session(db: Session = Depends(get_db)):
    """
    Restore session from saved cookies
    """
    try:
        # Get active session from database
        session = db.query(LinkedInSession).filter(
            LinkedInSession.is_active == True
        ).first()

        if not session or not session.cookies:
            raise HTTPException(status_code=404, detail="No active session found")

        bot = get_linkedin_bot()

        # Start browser if needed
        if not bot.browser:
            await bot.start_browser()

        # Restore session
        success = await bot.restore_session(session.cookies)

        if not success:
            session.is_active = False
            db.commit()
            raise HTTPException(status_code=401, detail="Session restoration failed")

        # Update last activity
        session.last_activity = datetime.utcnow()
        db.commit()

        return MessageResponse(
            message="Session restored successfully",
            success=True,
            data={"email": session.email}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Session restoration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
