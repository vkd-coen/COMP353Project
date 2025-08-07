# COMP353Project

This project is a web application built using FastAPI and Jinja2 templates. It provides various functionalities related to managing locations, family members, club members, personnel, team formations, hobbies, payment details, teams, team members, email logs, and formation assignments.

## Features
- Manage locations, family members, and secondary family members
- Manage club members and personnel
- Create and manage team formations
- Track hobbies and payment details
- Manage teams and team members
- Log emails and manage formation assignments
## Technologies Used
- FastAPI
- Jinja2
- MySQL
- pymysql
- python-dotenv
- Uvicorn
- SQLAlchemy
- Pydantic
- HTML/CSS
- JavaScript
- Bootstrap
## Configuration
The application connects to a MySQL database.
The configuration is managed using environment variables stored in a `.env` file.

## How to run the project
1. Clone the repository
2. Navigate to the project directory
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:
   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```    
    - On macOS/Linux:
      ```bash
        source .venv/bin/activate
        ```
5. Install the required packages:
    ```bash
    pip install -r requirements.txt
    ```
6. Start the FastAPI server:
    ```bash
    uvicorn app.main:app --reload
    ```
7. Open your web browser and navigate to `http://localhost:8000` to view the application.
