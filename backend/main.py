from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv

from database import get_db, engine, Base
from models import Technician, Assignment, Ticket, SystemConfig
from schemas import (
    TechnicianCreate, TechnicianUpdate, TechnicianResponse,
    TicketResponse, SystemConfigResponse, AssignmentResponse
)
from services.round_robin import RoundRobinAssigner
from services.email_parser import EmailParser
from services.footprints_automation import FootprintsAutomation

load_dotenv()

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ticketer API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
round_robin = RoundRobinAssigner()
email_parser = EmailParser()
footprints = FootprintsAutomation()

@app.get("/")
async def root():
    return {"message": "Ticketer API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Technician endpoints
@app.post("/technicians/", response_model=TechnicianResponse)
async def create_technician(technician: TechnicianCreate, db: Session = Depends(get_db)):
    db_technician = Technician(**technician.dict())
    db.add(db_technician)
    db.commit()
    db.refresh(db_technician)
    
    # Create assignment record
    assignment = Assignment(
        technician_id=db_technician.id,
        assignment_order=db.query(Assignment).count()
    )
    db.add(assignment)
    db.commit()
    
    return db_technician

@app.get("/technicians/", response_model=List[TechnicianResponse])
async def list_technicians(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    technicians = db.query(Technician).offset(skip).limit(limit).all()
    return technicians

@app.get("/technicians/{technician_id}", response_model=TechnicianResponse)
async def get_technician(technician_id: int, db: Session = Depends(get_db)):
    technician = db.query(Technician).filter(Technician.id == technician_id).first()
    if not technician:
        raise HTTPException(status_code=404, detail="Technician not found")
    return technician

@app.put("/technicians/{technician_id}", response_model=TechnicianResponse)
async def update_technician(
    technician_id: int, 
    technician_update: TechnicianUpdate, 
    db: Session = Depends(get_db)
):
    technician = db.query(Technician).filter(Technician.id == technician_id).first()
    if not technician:
        raise HTTPException(status_code=404, detail="Technician not found")
    
    for key, value in technician_update.dict(exclude_unset=True).items():
        setattr(technician, key, value)
    
    db.commit()
    db.refresh(technician)
    return technician

@app.delete("/technicians/{technician_id}")
async def delete_technician(technician_id: int, db: Session = Depends(get_db)):
    technician = db.query(Technician).filter(Technician.id == technician_id).first()
    if not technician:
        raise HTTPException(status_code=404, detail="Technician not found")
    
    # Delete assignment record
    db.query(Assignment).filter(Assignment.technician_id == technician_id).delete()
    db.delete(technician)
    db.commit()
    return {"message": "Technician deleted successfully"}

# Assignment endpoints
@app.get("/assignments/", response_model=List[AssignmentResponse])
async def list_assignments(db: Session = Depends(get_db)):
    assignments = db.query(Assignment).join(Technician).order_by(Assignment.assignment_order).all()
    return assignments

@app.get("/assignments/next")
async def get_next_assignment(db: Session = Depends(get_db)):
    next_technician = round_robin.get_next_technician(db)
    if not next_technician:
        raise HTTPException(status_code=404, detail="No available technicians")
    return {"technician_id": next_technician.id, "technician_name": next_technician.name}

# Ticket endpoints
@app.get("/tickets/", response_model=List[TicketResponse])
async def list_tickets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    tickets = db.query(Ticket).offset(skip).limit(limit).all()
    return tickets

@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

# Email processing endpoint (called by n8n)
@app.post("/process-email/")
async def process_email(email_data: dict, db: Session = Depends(get_db)):
    try:
        # Parse email content
        parsed_data = email_parser.parse_email(email_data)
        
        # Get next technician
        technician = round_robin.get_next_technician(db)
        if not technician:
            raise HTTPException(status_code=404, detail="No available technicians")
        
        # Create ticket record
        ticket = Ticket(
            email_subject=email_data.get('subject', ''),
            email_from=email_data.get('from', ''),
            email_body=email_data.get('body', ''),
            technician_id=technician.id,
            status='processing',
            parsed_data=parsed_data
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        
        # Create ticket in Footprints
        try:
            footprints_id = await footprints.create_ticket(parsed_data)
            ticket.footprints_ticket_id = footprints_id
            ticket.status = 'completed'
        except Exception as e:
            ticket.status = 'failed'
            ticket.error_message = str(e)
        
        db.commit()
        
        return {
            "ticket_id": ticket.id,
            "technician": technician.name,
            "footprints_id": ticket.footprints_ticket_id,
            "status": ticket.status
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing email: {str(e)}")

# System configuration endpoints
@app.get("/config/", response_model=List[SystemConfigResponse])
async def get_config(db: Session = Depends(get_db)):
    config = db.query(SystemConfig).all()
    return config

@app.put("/config/{key}")
async def update_config(key: str, value: str, db: Session = Depends(get_db)):
    config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration key not found")
    
    config.value = value
    db.commit()
    return {"message": f"Configuration {key} updated successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
