from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Technician(Base):
    __tablename__ = "technicians"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    teams_webhook_url = Column(Text)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    assignments = relationship("Assignment", back_populates="technician")
    tickets = relationship("Ticket", back_populates="technician")

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    technician_id = Column(Integer, ForeignKey("technicians.id"))
    assignment_order = Column(Integer, nullable=False)
    last_assigned = Column(DateTime)
    created_at = Column(DateTime, default=func.now())

    # Relationships
    technician = relationship("Technician", back_populates="assignments")

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    email_subject = Column(String(500))
    email_from = Column(String(255))
    email_body = Column(Text)
    technician_id = Column(Integer, ForeignKey("technicians.id"))
    footprints_ticket_id = Column(String(100))
    status = Column(String(50), default='pending')
    parsed_data = Column(JSON)
    error_message = Column(Text)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    technician = relationship("Technician", back_populates="tickets")

class SystemConfig(Base):
    __tablename__ = "system_config"

    key = Column(String(100), primary_key=True)
    value = Column(Text)
    description = Column(Text)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
