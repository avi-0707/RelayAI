import asyncio
import random
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.lead_repository import LeadRepository
from app.repositories.call_repository import CallRepository
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.activity_repository import ActivityRepository
from app.websocket.manager import ws_manager

class SimulationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.call_repo = CallRepository(db)
        self.appointment_repo = AppointmentRepository(db)
        self.activity_repo = ActivityRepository(db)

    async def execute_simulation(self):
        """
        Executes an asynchronous backend simulation workflow:
        1. Ingests a new Lead.
        2. Initiates AI Voice Call.
        3. Streams live transcript turns over WebSockets.
        4. Computes intent, confidence & qualification.
        5. Books calendar appointment.
        6. Updates metrics & activity logs.
        """
        pool = [
          {"name": "Priya Malhotra", "email": "priya.m@global.com", "phone": "+91 98210 11223", "company": "Malhotra Tech"},
          {"name": "Siddharth Rao", "email": "siddharth@innovate.io", "phone": "+91 97112 33445", "company": "Rao Tech Ventures"},
          {"name": "Kavita Kapoor", "email": "kavita@kapoorgroup.in", "phone": "+91 98199 44556", "company": "Kapoor Capital"},
          {"name": "Michael Chang", "email": "mchang@apexlogistics.com", "phone": "+1 (555) 432-8765", "company": "Apex Corp"}
        ]
        chosen = random.choice(pool)
        timestamp = datetime.now().strftime("%I:%M %p")

        # 1. Create Lead in DB
        lead_dict = {
            "name": chosen["name"],
            "phone": chosen["phone"],
            "email": chosen["email"],
            "company": chosen["company"],
            "avatar": f"https://images.unsplash.com/photo-1534528741775?auto=format&fit=crop&w=150&q=80",
            "source": random.choice(["Meta Ads", "Google Ads"]),
            "status": "booked",
            "confidence_score": 96,
            "industry": "real_estate",
            "qualification_answers": [
                {"question": "Property Type", "answer": "3BHK Penthouse (1800 sq ft)"},
                {"question": "Budget Range", "answer": "₹1.2 Cr ($145,000+)"},
                {"question": "Loan Status", "answer": "Pre-approved with HDFC Bank"}
            ],
            "internal_notes": "Backend simulated lead ingested via FastAPI & WebSockets.",
            "intelligence_summary": {
                "intent": "Buy 3BHK Luxury Penthouse",
                "keyPoints": ["Budget: ₹1.2 Cr", "HDFC Pre-approved Loan", "Moving within 60 days"],
                "timeline": "Immediate",
                "budget": "₹1.2 Cr ($145,000)",
                "qualificationVerdict": "Instant AI Qualified & Booked",
                "objectionsDetected": ["None"],
                "buyingIntentScore": 96,
                "appointmentProbability": 95,
                "recommendedSalesStrategy": "Assign Senior Director Rohan for Saturday 2 PM VIP Tour",
                "riskLevel": "Low"
            },
            "conversation": [
                {"id": "c1", "sender": "ai", "text": f"Hello {chosen['name']}! Thank you for your inquiry with Apex Sky Villas. Am I speaking with {chosen['name']}?", "timestamp": "00:03", "sentiment": "positive"},
                {"id": "c2", "sender": "customer", "text": "Yes, hi! I saw the ad for 3BHK penthouses and wanted details.", "timestamp": "00:14", "sentiment": "positive"},
                {"id": "c3", "sender": "ai", "text": "Excellent! I have qualified your requirement and reserved Saturday at 2:00 PM IST for your site visit. Invite sent!", "timestamp": "00:35", "sentiment": "positive"}
            ]
        }

        lead = await self.lead_repo.create(lead_dict)

        # Broadcast lead.created
        await ws_manager.broadcast("lead.created", {
            "id": str(lead.id),
            "name": lead.name,
            "phone": lead.phone,
            "email": lead.email,
            "source": lead.source,
            "status": lead.status,
            "confidenceScore": lead.confidence_score,
            "createdAt": "Just now"
        })

        # 2. Create Call in DB
        call_dict = {
            "lead_id": lead.id,
            "lead_name": lead.name,
            "phone": lead.phone,
            "agent_name": "Maya AI Agent",
            "status": "completed",
            "duration": "2m 15s",
            "sentiment": "Positive",
            "outcome": "Booked Appointment",
            "industry": "real_estate"
        }
        call = await self.call_repo.create(call_dict)

        # Broadcast call.started
        await ws_manager.broadcast("call.started", {
            "id": str(call.id),
            "leadName": lead.name,
            "status": "active"
        })

        # 3. Create Appointment in DB
        app_dict = {
            "lead_id": lead.id,
            "lead_name": lead.name,
            "lead_email": lead.email,
            "title": f"Apex Sky Villas Site Tour ({lead.name})",
            "date": "2026-07-25",
            "time": "15:00",
            "status": "confirmed",
            "agent_name": "Maya AI",
            "notes": "Automated instant booking via FastAPI Simulation Engine",
            "industry": "real_estate"
        }
        appointment = await self.appointment_repo.create(app_dict)

        # Broadcast appointment.booked
        await ws_manager.broadcast("appointment.booked", {
            "id": str(appointment.id),
            "leadName": lead.name,
            "title": appointment.title,
            "date": appointment.date,
            "time": appointment.time
        })

        # 4. Create Activity in DB
        act_dict = {
            "timestamp": timestamp,
            "title": f"✓ {lead.name} Answered & Booked",
            "lead_name": lead.name,
            "steps": ["Lead Ingested (FastAPI)", "AI Ringing (sub-4s)", f"{lead.name} Answered", "Qualification Passed (96%)", "Calendar Slot Booked", "CRM & WhatsApp Alert Sent"],
            "status": "success",
            "industry": "real_estate"
        }
        activity = await self.activity_repo.create(act_dict)

        # Broadcast activity.added & metrics.updated
        await ws_manager.broadcast("activity.added", {
            "id": str(activity.id),
            "timestamp": timestamp,
            "title": activity.title,
            "leadName": lead.name,
            "steps": activity.steps
        })

        await ws_manager.broadcast("metrics.updated", {
            "lastUpdatedField": "todaysLeads",
            "revenueBump": 140000
        })

        return {
            "status": "success",
            "message": f"Simulation completed for lead {lead.name}",
            "lead_id": str(lead.id)
        }
