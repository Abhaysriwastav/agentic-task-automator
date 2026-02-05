# AI Email & Calendar Assistant

This project is an "Agentic" Task Automator that uses AI to understand emails/texts and automatically schedule events in a database. It allows you to use Open Source LLMs (like Mistral via Ollama) or OpenAI.

## Prerequisites

-   **Python 3.10+**
-   **Redis**: Required for Celery (background task processing).
-   **Ollama**: Required to run the LLM locally (free, private).

## 1. Setup Redis

Redis is used as the message broker for Celery.

### Mac (Homebrew)
```bash
brew install redis
brew services start redis
```

### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install redis-server
sudo service redis-server start
```

### Verify Redis is Running
```bash
redis-cli ping
# Output should be: PONG
```

## 2. Setup Ollama (Local LLM)

Ollama allows you to run large language models locally.

1.  **Download & Install**: Visit [ollama.com](https://ollama.com) and download for your OS.
2.  **Pull the Model**: Open your terminal and run:
    ```bash
    ollama run mistral
    ```
    *This downloads the Mistral 7B model. You can keep this terminal open or close it; the Ollama service runs in the background.*

### API Keys for Ollama
Ollama **does not require a real API Key**. However, the Python client (which is compatible with OpenAI) requires *some* value to be present.
-   In your `.env` file, we set `OPENAI_API_KEY=dummy` or `ollama`. This is intentional and correct.
-   The critical part is `LLM_BASE_URL=http://localhost:11434/v1`, which points the client to your local Ollama server instead of OpenAI's servers.

## 3. Project Installation

1.  **Create a Virtual Environment** (optional but recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Variables**:
    Check the `.env` file in the root directory. Ensure it looks like this for local development:
    ```ini
    # .env
    LLM_BASE_URL=http://localhost:11434/v1
    LLM_MODEL_NAME=mistral
    OPENAI_API_KEY=dummy

    DJANGO_SECRET_KEY=secret_key
    DEBUG=True
    CELERY_BROKER_URL=redis://localhost:6379/0
    ```

4.  **Database Migration**:
    ```bash
    python manage.py migrate
    ```

## 4. Running the Application

You need two terminal windows running side-by-side.

**Terminal 1: Django API Server**
```bash
python manage.py runserver
```

**Terminal 2: Celery Worker**
```bash
celery -A config worker --loglevel=info
```

## 5. Usage

Send a POST request to the Webhook to test the parsing and scheduling.

**Example using cURL:**
```bash
curl -X POST http://127.0.0.1:8000/api/webhook/ \
     -H "Content-Type: application/json" \
     -d '{"message": "Schedule a team sync for next Friday at 2 PM"}'
```

**Expected Output:**
1.  **Celery Terminal**: You will see logs indicating the task was received, the LLM extracted the intent, and an Event was created.
2.  **Django Terminal**: You will see a simulated notification print:
    ```
    >>> NOTIFICATION: Event 'Team Sync' scheduled for 202X-XX-XX... <<<
    ```
