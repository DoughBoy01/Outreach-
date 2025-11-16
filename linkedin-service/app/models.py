from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class OutreachStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SENT = "sent"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    RESPONDED = "responded"
    FAILED = "failed"


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class Prospect(Base):
    __tablename__ = "prospects"

    id = Column(Integer, primary_key=True, index=True)
    linkedin_url = Column(String, unique=True, nullable=False, index=True)
    first_name = Column(String)
    last_name = Column(String)
    full_name = Column(String)
    headline = Column(String)
    company = Column(String)
    title = Column(String)
    location = Column(String)
    profile_picture_url = Column(String)
    about = Column(Text)
    email = Column(String)
    phone = Column(String)

    # Metadata
    is_connected = Column(Boolean, default=False)
    connection_date = Column(DateTime, nullable=True)
    tags = Column(JSON, default=list)
    custom_fields = Column(JSON, default=dict)

    # Tracking
    last_contacted = Column(DateTime, nullable=True)
    last_response = Column(DateTime, nullable=True)
    response_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    outreach_history = relationship("OutreachHistory", back_populates="prospect")
    messages = relationship("Message", back_populates="prospect")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    status = Column(SQLEnum(CampaignStatus), default=CampaignStatus.DRAFT)

    # Settings
    max_requests_per_day = Column(Integer, default=20)
    max_messages_per_day = Column(Integer, default=50)
    min_delay_minutes = Column(Integer, default=2)
    max_delay_minutes = Column(Integer, default=5)

    # Template IDs
    connection_template_id = Column(Integer, ForeignKey("message_templates.id"), nullable=True)

    # Statistics
    total_prospects = Column(Integer, default=0)
    connections_sent = Column(Integer, default=0)
    connections_accepted = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    responses_received = Column(Integer, default=0)

    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    outreach_history = relationship("OutreachHistory", back_populates="campaign")
    sequences = relationship("MessageSequence", back_populates="campaign")


class MessageTemplate(Base):
    __tablename__ = "message_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    subject = Column(String, nullable=True)
    content = Column(Text, nullable=False)
    template_type = Column(String)  # connection_request, first_message, follow_up, etc.

    # Variables available: {first_name}, {last_name}, {company}, {title}, {custom_var}
    variables = Column(JSON, default=list)

    # A/B Testing
    variant_name = Column(String, nullable=True)

    # Performance
    times_used = Column(Integer, default=0)
    acceptance_rate = Column(Integer, default=0)
    response_rate = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class MessageSequence(Base):
    __tablename__ = "message_sequences"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    step_number = Column(Integer, nullable=False)
    template_id = Column(Integer, ForeignKey("message_templates.id"))
    delay_days = Column(Integer, default=0)

    # Conditions
    send_only_if_no_response = Column(Boolean, default=True)
    send_only_if_connected = Column(Boolean, default=False)

    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    campaign = relationship("Campaign", back_populates="sequences")


class OutreachHistory(Base):
    __tablename__ = "outreach_history"

    id = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)

    action_type = Column(String)  # connection_request, message, profile_view
    status = Column(SQLEnum(OutreachStatus), default=OutreachStatus.PENDING)

    message_content = Column(Text, nullable=True)
    template_id = Column(Integer, ForeignKey("message_templates.id"), nullable=True)

    # Result
    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)

    # Metadata
    metadata = Column(JSON, default=dict)

    # Timestamps
    scheduled_at = Column(DateTime, nullable=True)
    executed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    prospect = relationship("Prospect", back_populates="outreach_history")
    campaign = relationship("Campaign", back_populates="outreach_history")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))

    direction = Column(String)  # sent, received
    content = Column(Text)
    is_read = Column(Boolean, default=False)

    # Metadata
    linkedin_message_id = Column(String, nullable=True)
    metadata = Column(JSON, default=dict)

    # Timestamps
    sent_at = Column(DateTime, nullable=True)
    received_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    prospect = relationship("Prospect", back_populates="messages")


class LinkedInSession(Base):
    __tablename__ = "linkedin_sessions"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)

    # Session data
    cookies = Column(JSON)
    csrf_token = Column(String, nullable=True)

    # Status
    is_active = Column(Boolean, default=False)
    last_activity = Column(DateTime, nullable=True)

    # Rate limiting tracking
    connections_today = Column(Integer, default=0)
    messages_today = Column(Integer, default=0)
    profile_views_today = Column(Integer, default=0)
    last_reset = Column(DateTime, server_default=func.now())

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)

    # Metrics
    connection_requests_sent = Column(Integer, default=0)
    connection_requests_accepted = Column(Integer, default=0)
    messages_sent = Column(Integer, default=0)
    responses_received = Column(Integer, default=0)
    profile_views = Column(Integer, default=0)

    # Calculated rates
    acceptance_rate = Column(Integer, default=0)  # Percentage
    response_rate = Column(Integer, default=0)  # Percentage

    created_at = Column(DateTime, server_default=func.now())
