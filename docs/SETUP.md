# Setup
1. Install Python 3.12, Git, VS Code (with the Python extension). Docker Desktop is optional.
2. Unzip and open the folder in VS Code. Open a terminal.
3. Create the environment:

       python -m venv .venv            # python3 on macOS/Linux
       .venv\Scripts\activate          # Windows Command Prompt
       source .venv/bin/activate       # macOS/Linux
       pip install -r requirements.txt

4. Copy .env.example to .env. Set APP_API_KEY to a long random value.
   GEMINI_API_KEY is optional (from Google AI Studio; check the model name there).
5. Run:

       python -m pipeline.run
       python -m unittest discover -s tests
       uvicorn app.main:app --reload --env-file .env

6. Open http://localhost:8000, enter your APP_API_KEY and ask a question.
7. Docker: docker build -t healthcare . then docker run -p 8000:8000 --env-file .env healthcare
8. GitHub: git init, git add ., git commit -m "first version", then push to a new repository.
9. Render: New > Blueprint, pick the repository, enter the two keys.
   The deployed app uses sample_data, loaded when the image is built.
