# Ticketer - Automated IT Help Desk System

An automated system that monitors forwarded helpdesk emails and creates tickets in BMC Footprints using AI-powered web automation.

## Features

- **Email Monitoring**: Automatically processes forwarded helpdesk emails from IT managers
- **Smart Parsing**: Extracts ticket information from both structured and unstructured emails
- **Round-Robin Assignment**: Automatically assigns tickets to available technicians
- **BMC Footprints Integration**: Creates tickets using web automation with Playwright
- **Teams Notifications**: Sends notifications to assigned technicians via Microsoft Teams
- **Admin Dashboard**: Web interface for managing technicians and system configuration

## Architecture

- **Backend**: FastAPI with Python services
- **Frontend**: React.js with Material-UI
- **Workflow Engine**: n8n for email monitoring and automation
- **Database**: PostgreSQL for data persistence
- **Web Automation**: Playwright for BMC Footprints interaction
- **Deployment**: Docker Compose for easy local deployment

## Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/DiceBanga/ticketer.git
   cd ticketer
   ```

2. **Start the services**:
   ```bash
   docker-compose up -d
   ```

3. **Access the applications**:
   - Frontend: http://localhost
   - API: http://localhost/api
   - n8n: http://localhost/n8n (admin/ticketer_n8n)

## Development

### Backend Development
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm start
```

## License

Internal use only - LIU IT Department