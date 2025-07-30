# COMP353Project

1. Put everything in github 
2. Add everyone on github
3. Correct ER Diagram
4. Correct Relations
5. Make the correct changes in the tables e.g. minimum age, id auto increment, list of hobbies...
6. Implement new tables like Secondary Family Member, Team Formation...
7. Create the queries necessary
8. Decide on the stack
9. Create design for GUI
10. Implement GUI (website)
11. Connect server & GUI
12. TEST EVERYTHING
13. Report
For next meeting, we need to verify:
What to put in the GUI
What is different from the old tables
If there's any info we feel is missing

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
6. Create a `.env` file in the root directory with the following content (replace with your actual database credentials):
    ```
    DB_HOST=
    DB_PORT=
    DB_NAME=
    DB_USER=
    DB_PASS=
    ```
7. Start the FastAPI server:
    ```bash
    uvicorn app.main:app --reload
    ```
8. Open your web browser and navigate to `http://localhost:8000` to view the application.
