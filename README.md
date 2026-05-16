# SERA Backend

This is the backend for the SERA (Supportive Emotional Response Assistant) application.

## Setup Instructions

1. **Clone the repository and navigate to the backend folder:**
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements/dev.txt
   ```

4. **Set up the `.env` file:**
   Copy the provided `.env` variables or create your own based on the existing `.env` file. Make sure to update the `GROQ_API_KEY` and `DATABASE_URL`.

5. **Run Database Migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the Development Server:**
   ```bash
   python manage.py runserver
   ```
