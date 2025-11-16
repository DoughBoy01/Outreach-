from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    Prospect as ProspectSchema,
    ProspectCreate,
    ProspectUpdate,
    MessageResponse
)
from app.models import Prospect
from app.automation.linkedin import get_linkedin_bot
from loguru import logger
from typing import List, Optional

router = APIRouter(prefix="/prospects", tags=["Prospects"])


@router.post("/", response_model=ProspectSchema)
def create_prospect(
    prospect: ProspectCreate,
    db: Session = Depends(get_db)
):
    """
    Add a new prospect to the database
    """
    try:
        # Check if prospect already exists
        existing = db.query(Prospect).filter(
            Prospect.linkedin_url == prospect.linkedin_url
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="Prospect already exists")

        # Create new prospect
        db_prospect = Prospect(**prospect.model_dump())
        db.add(db_prospect)
        db.commit()
        db.refresh(db_prospect)

        logger.info(f"Created prospect: {prospect.linkedin_url}")
        return db_prospect

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating prospect: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[ProspectSchema])
def list_prospects(
    skip: int = 0,
    limit: int = 100,
    is_connected: Optional[bool] = None,
    company: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List all prospects with optional filters
    """
    query = db.query(Prospect)

    if is_connected is not None:
        query = query.filter(Prospect.is_connected == is_connected)

    if company:
        query = query.filter(Prospect.company.ilike(f"%{company}%"))

    prospects = query.offset(skip).limit(limit).all()
    return prospects


@router.get("/{prospect_id}", response_model=ProspectSchema)
def get_prospect(
    prospect_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific prospect by ID
    """
    prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()

    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")

    return prospect


@router.put("/{prospect_id}", response_model=ProspectSchema)
def update_prospect(
    prospect_id: int,
    prospect_update: ProspectUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a prospect's information
    """
    prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()

    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")

    # Update fields
    update_data = prospect_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(prospect, field, value)

    db.commit()
    db.refresh(prospect)

    logger.info(f"Updated prospect: {prospect_id}")
    return prospect


@router.delete("/{prospect_id}", response_model=MessageResponse)
def delete_prospect(
    prospect_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a prospect
    """
    prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()

    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")

    db.delete(prospect)
    db.commit()

    logger.info(f"Deleted prospect: {prospect_id}")

    return MessageResponse(
        message=f"Prospect {prospect_id} deleted successfully",
        success=True
    )


@router.post("/{prospect_id}/scrape", response_model=ProspectSchema)
async def scrape_prospect_profile(
    prospect_id: int,
    db: Session = Depends(get_db)
):
    """
    Scrape and update prospect information from LinkedIn profile
    """
    try:
        prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()

        if not prospect:
            raise HTTPException(status_code=404, detail="Prospect not found")

        # Scrape profile
        bot = get_linkedin_bot()
        if not bot.is_logged_in:
            raise HTTPException(status_code=401, detail="Not logged in to LinkedIn")

        result = await bot.scrape_profile(prospect.linkedin_url)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Scraping failed"))

        # Update prospect with scraped data
        profile_data = result["data"]
        for key, value in profile_data.items():
            if hasattr(prospect, key) and value:
                setattr(prospect, key, value)

        db.commit()
        db.refresh(prospect)

        logger.info(f"Scraped and updated prospect: {prospect_id}")
        return prospect

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error scraping prospect: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk/import", response_model=MessageResponse)
def bulk_import_prospects(
    prospects: List[ProspectCreate],
    db: Session = Depends(get_db)
):
    """
    Bulk import prospects from a list
    """
    try:
        created_count = 0
        skipped_count = 0

        for prospect_data in prospects:
            # Check if already exists
            existing = db.query(Prospect).filter(
                Prospect.linkedin_url == prospect_data.linkedin_url
            ).first()

            if existing:
                skipped_count += 1
                continue

            # Create new prospect
            db_prospect = Prospect(**prospect_data.model_dump())
            db.add(db_prospect)
            created_count += 1

        db.commit()

        logger.info(f"Bulk import: {created_count} created, {skipped_count} skipped")

        return MessageResponse(
            message=f"Bulk import completed",
            success=True,
            data={
                "created": created_count,
                "skipped": skipped_count,
                "total": len(prospects)
            }
        )

    except Exception as e:
        logger.error(f"Bulk import error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
