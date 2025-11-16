from pydantic import BaseModel, HttpUrl, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models import OutreachStatus, CampaignStatus


# Prospect Schemas
class ProspectBase(BaseModel):
    linkedin_url: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    headline: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    tags: List[str] = []
    custom_fields: Dict[str, Any] = {}


class ProspectCreate(ProspectBase):
    pass


class ProspectUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    headline: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    tags: Optional[List[str]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    is_connected: Optional[bool] = None


class Prospect(ProspectBase):
    id: int
    is_connected: bool
    connection_date: Optional[datetime]
    last_contacted: Optional[datetime]
    last_response: Optional[datetime]
    response_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Campaign Schemas
class CampaignBase(BaseModel):
    name: str
    description: Optional[str] = None
    max_requests_per_day: int = 20
    max_messages_per_day: int = 50
    min_delay_minutes: int = 2
    max_delay_minutes: int = 5


class CampaignCreate(CampaignBase):
    connection_template_id: Optional[int] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CampaignStatus] = None
    max_requests_per_day: Optional[int] = None
    max_messages_per_day: Optional[int] = None


class Campaign(CampaignBase):
    id: int
    status: CampaignStatus
    total_prospects: int
    connections_sent: int
    connections_accepted: int
    messages_sent: int
    responses_received: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Message Template Schemas
class MessageTemplateBase(BaseModel):
    name: str
    subject: Optional[str] = None
    content: str
    template_type: str
    variables: List[str] = []
    variant_name: Optional[str] = None


class MessageTemplateCreate(MessageTemplateBase):
    pass


class MessageTemplate(MessageTemplateBase):
    id: int
    times_used: int
    acceptance_rate: float
    response_rate: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Outreach Schemas
class ConnectionRequestCreate(BaseModel):
    prospect_id: int
    message: Optional[str] = None
    campaign_id: Optional[int] = None
    template_id: Optional[int] = None


class ConnectionRequestBulk(BaseModel):
    prospect_ids: List[int]
    template_id: Optional[int] = None
    campaign_id: Optional[int] = None


class MessageSend(BaseModel):
    prospect_id: int
    content: str
    campaign_id: Optional[int] = None


class OutreachHistoryResponse(BaseModel):
    id: int
    prospect_id: int
    campaign_id: Optional[int]
    action_type: str
    status: OutreachStatus
    message_content: Optional[str]
    success: bool
    error_message: Optional[str]
    scheduled_at: Optional[datetime]
    executed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# Authentication Schemas
class LinkedInLogin(BaseModel):
    email: EmailStr
    password: str


class LinkedInSessionStatus(BaseModel):
    is_active: bool
    email: Optional[str]
    last_activity: Optional[datetime]
    connections_today: int
    messages_today: int
    profile_views_today: int
    rate_limit_reset: Optional[datetime]


# Analytics Schemas
class CampaignAnalytics(BaseModel):
    campaign_id: int
    campaign_name: str
    total_prospects: int
    connections_sent: int
    connections_accepted: int
    acceptance_rate: float
    messages_sent: int
    responses_received: int
    response_rate: float
    started_at: Optional[datetime]
    days_active: int


class DailyAnalytics(BaseModel):
    date: datetime
    connection_requests_sent: int
    connection_requests_accepted: int
    acceptance_rate: float
    messages_sent: int
    responses_received: int
    response_rate: float


# Health Check
class HealthCheck(BaseModel):
    status: str
    database: str
    linkedin_session: str
    version: str = "1.0.0"


# Generic Response
class MessageResponse(BaseModel):
    message: str
    success: bool
    data: Optional[Dict[str, Any]] = None
