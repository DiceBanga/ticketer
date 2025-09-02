from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime

class TechnicianBase(BaseModel):
    name: str
    email: EmailStr
    teams_webhook_url: Optional[str] = None
    is_available: bool = True

class TechnicianCreate(TechnicianBase):
    pass

class TechnicianUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    teams_webhook_url: Optional[str] = None
    is_available: Optional[bool] = None

class TechnicianResponse(TechnicianBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AssignmentResponse(BaseModel):
    id: int
    technician_id: int
    assignment_order: int
    last_assigned: Optional[datetime]
    created_at: datetime
    technician: TechnicianResponse

    class Config:
        from_attributes = True

class TicketBase(BaseModel):
    email_subject: Optional[str] = None
    email_from: Optional[str] = None
    email_body: Optional[str] = None
    status: str = 'pending'

class TicketResponse(TicketBase):
    id: int
    technician_id: Optional[int]
    footprints_ticket_id: Optional[str]
    parsed_data: Optional[Dict[str, Any]]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    technician: Optional[TechnicianResponse]

    class Config:
        from_attributes = True

class SystemConfigResponse(BaseModel):
    key: str
    value: str
    description: Optional[str]
    updated_at: datetime

    class Config:
        from_attributes = True

class EmailData(BaseModel):
    subject: str
    from_email: str
    body: str
    headers: Optional[Dict[str, str]] = None
