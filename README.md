# Nango + Zendesk Integration Backend

## Overview

This project provides a FastAPI backend integration that receives an email payload (subject, body, sender details) and uses the **Nango Proxy API** to create a corresponding ticket directly in a connected Zendesk account.

This backend acts as the bridge between incoming email events and the Zendesk API without requiring you to store Zendesk API keys or manage OAuth tokens locally.

## Prerequisites

- [Python 3.8+](https://www.python.org/downloads/)
- A [Zendesk](https://www.zendesk.com/) Account (Administrator access)
- A [Nango](https://www.nango.dev/) Account

## Configuration

### 1. Nango Setup

Before running the backend, you must configure the Zendesk Integration in Nango.

1.  Log in to your **Nango Dashboard**.
2.  Navigate to **Integrations** and add **Zendesk**.
3.  **Critical:** In the Scopes configuration for the Zendesk provider, ensure you explicitly add the following scopes:
    -   `read`
    -   `write`
    -   `tickets:write`
    
    *(Failure to include the `write` and `tickets:write` scopes will result in a `403 Forbidden` error when attempting to create a ticket).*

### 2. Connect an Account

You must create a valid connection (OAuth handshake) between your Nango workspace and a Zendesk instance.

1.  In Nango, go to the **Connections** tab.
2.  Create a new connection for the Zendesk integration.
3.  During the Zendesk authorization screen, verify that the application is requesting permission to "read and write tickets". Allow the request.
4.  Copy the resulting **Connection ID**.

### 3. Environment Variables

Create a `.env` file in the root directory of this project and add the following variables:

```ini
# Your Secret Key from the Nango Dashboard (Project Settings)
NANGO_SECRET_KEY=your_nango_secret_key

# The ID of the specific Zendesk connection you created
NANGO_CONNECTION_ID=your_connection_id

# The Provider Config Key defined in your Nango Integrations tab (e.g., 'zendesk')
NANGO_PROVIDER_CONFIG_KEY=zendesk
```

## Running the Application

1.  **Create a virtual environment (optional but recommended):**
    ```bash
    python -m venv venv
    
    # Activate on Windows:
    .\venv\Scripts\activate
    
    # Activate on macOS/Linux:
    source venv/bin/activate
    ```

2.  **Install dependencies:**
    ```bash
    pip install fastapi uvicorn httpx pydantic python-dotenv
    ```

3.  **Start the server:**
    ```bash
    uvicorn main:app --reload
    ```
    The server will start at `http://127.0.0.1:8000`.

## API Endpoints

### `GET /`
Health check endpoint to verify the server is running.
**Response:** `{"message": "Nango + Zendesk Integration Backend is running locally."}`

### `POST /process-email`
Receives an email payload and forwards it to Zendesk via Nango to create a ticket.

**Request Body (JSON):**
```json
{
  "subject": "Help with login",
  "body": "I cannot access my account. Please help.",
  "requester_email": "user@example.com",
  "requester_name": "Arya Trivedi"
}
```

**Success Response (200 OK):**
```json
{
  "status": "success",
  "message": "Zendesk ticket created successfully!",
  "ticket_id": 1234
}
```

## How It Works

1.  The FastAPI `/process-email` endpoint receives the incoming payload.
2.  The payload is formatted into the specific JSON structure required by Zendesk's `/api/v2/tickets.json` endpoint.
3.  Instead of sending the request directly to Zendesk, the application sends the request to the **Nango Proxy URL** (`https://api.nango.dev/proxy/api/v2/tickets.json`).
4.  The request includes headers (`Connection-Id`, `Provider-Config-Key`, and `Authorization: Bearer <NANGO_SECRET_KEY>`).
5.  Nango receives the request, attaches the active Zendesk OAuth tokens for that connection, forwards it to Zendesk, and returns Zendesk's response back to the application.
