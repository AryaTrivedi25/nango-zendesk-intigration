import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Email to Zendesk Integrator")

# Configuration
NANGO_SECRET_KEY = os.getenv("NANGO_SECRET_KEY")
CONNECTION_ID = os.getenv("NANGO_CONNECTION_ID")
PROVIDER_CONFIG_KEY = os.getenv("NANGO_PROVIDER_CONFIG_KEY")

# Data model representing the email you want to turn into a ticket
class EmailPayload(BaseModel):
    subject: str
    body: str
    requester_email: str
    requester_name: str

@app.post("/process-email")
async def process_email_to_zendesk(email: EmailPayload):
    """
    Receives an email payload and creates a Zendesk ticket via Nango's Proxy API.
    """
    if not all([NANGO_SECRET_KEY, CONNECTION_ID, PROVIDER_CONFIG_KEY]):
        raise HTTPException(status_code=500, detail="Missing Nango environment variables.")

    # Nango Proxy URL routes the request directly to Zendesk's /api/v2/tickets.json endpoint
    nango_proxy_url = "https://api.nango.dev/proxy/api/v2/tickets.json"

    # Zendesk Ticket Payload
    zendesk_payload = {
        "ticket": {
            "subject": email.subject,
            "comment": {
                "body": email.body
            },
            "requester": {
                "name": email.requester_name,
                "email": email.requester_email
            }
        }
    }

    headers = {
        "Authorization": f"Bearer {NANGO_SECRET_KEY}",
        "Connection-Id": CONNECTION_ID,
        "Provider-Config-Key": PROVIDER_CONFIG_KEY,
        "Content-Type": "application/json"
    }

    try:
        # We use an async HTTP client to make the proxy request to Nango
        async with httpx.AsyncClient() as client:
            response = await client.post(
                nango_proxy_url,
                json=zendesk_payload,
                headers=headers
            )
            
        response.raise_for_status() # Raise exception for 4xx/5xx errors
        
        ticket_data = response.json()
        return {
            "status": "success",
            "message": "Zendesk ticket created successfully!",
            "ticket_id": ticket_data.get("ticket", {}).get("id")
        }

    except httpx.HTTPStatusError as e:
        # Extract Zendesk/Nango error details if available
        error_detail = e.response.text
        raise HTTPException(status_code=e.response.status_code, detail=f"Failed to create ticket: {error_detail}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "Nango + Zendesk Integration Backend is running locally."}
