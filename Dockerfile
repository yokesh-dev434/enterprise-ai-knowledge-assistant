# 1. Start with an official lightweight Python image
FROM python:3.12-slim

# 2. Create and move into the /app folder inside the container
WORKDIR /app

# 3. Copy requirements first and install libraries (caches builds faster)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy all your project code (app/, app_pages/, data/, streamlit_app.py) into /app
COPY . .

# 5. Document the ports your FastAPI (8000) and Streamlit (8501) use
EXPOSE 8000 8501

# 6. Default command when the container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
