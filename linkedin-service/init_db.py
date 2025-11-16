"""
Database Initialization Script

Run this script to initialize the database with tables and sample data
"""

from app.database import engine, SessionLocal, Base
from app.models import (
    Prospect,
    Campaign,
    MessageTemplate,
    CampaignStatus
)
from loguru import logger


def init_database():
    """Initialize database with tables"""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created successfully")


def create_sample_templates():
    """Create sample message templates"""
    db = SessionLocal()

    try:
        # Check if templates already exist
        existing = db.query(MessageTemplate).first()
        if existing:
            logger.info("Sample templates already exist, skipping...")
            return

        logger.info("Creating sample message templates...")

        templates = [
            MessageTemplate(
                name="Professional Connection Request",
                content="Hi {first_name}, I came across your profile and was impressed by your work at {company}. I'd love to connect and learn more about your experience in {title}.",
                template_type="connection_request",
                variables=["first_name", "company", "title"]
            ),
            MessageTemplate(
                name="Casual Connection Request",
                content="Hey {first_name}! I noticed we're both in the {location} area. Would be great to connect!",
                template_type="connection_request",
                variables=["first_name", "location"]
            ),
            MessageTemplate(
                name="Welcome Message",
                content="Thanks for connecting, {first_name}! I'm excited to be in touch. How are things going at {company}?",
                template_type="first_message",
                variables=["first_name", "company"]
            ),
            MessageTemplate(
                name="Follow-up Message",
                content="Hi {first_name}, just wanted to follow up on my previous message. Would love to hear your thoughts!",
                template_type="follow_up",
                variables=["first_name"]
            ),
            MessageTemplate(
                name="Value Proposition",
                content="Hi {first_name}, I noticed you work in {title}. I thought you might find value in [your product/service]. Would you be open to a quick chat?",
                template_type="first_message",
                variables=["first_name", "title"]
            )
        ]

        for template in templates:
            db.add(template)

        db.commit()
        logger.info(f"✅ Created {len(templates)} sample message templates")

    except Exception as e:
        logger.error(f"Error creating sample templates: {str(e)}")
        db.rollback()
    finally:
        db.close()


def create_sample_campaign():
    """Create a sample campaign"""
    db = SessionLocal()

    try:
        # Check if campaign exists
        existing = db.query(Campaign).first()
        if existing:
            logger.info("Sample campaign already exists, skipping...")
            return

        logger.info("Creating sample campaign...")

        # Get first template
        template = db.query(MessageTemplate).first()

        campaign = Campaign(
            name="Sample Outreach Campaign",
            description="A sample campaign to get started with LinkedIn outreach",
            status=CampaignStatus.DRAFT,
            max_requests_per_day=20,
            max_messages_per_day=50,
            min_delay_minutes=2,
            max_delay_minutes=5,
            connection_template_id=template.id if template else None
        )

        db.add(campaign)
        db.commit()

        logger.info("✅ Created sample campaign")

    except Exception as e:
        logger.error(f"Error creating sample campaign: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    logger.info("🗄️ Initializing LinkedIn Outreach Database...")

    init_database()
    create_sample_templates()
    create_sample_campaign()

    logger.info("✅ Database initialization complete!")
    logger.info("\nNext steps:")
    logger.info("1. Update .env with your LinkedIn credentials")
    logger.info("2. Start the API: uvicorn app.main:app --reload")
    logger.info("3. Login via API: POST /auth/login")
    logger.info("4. Import workflows into n8n")
