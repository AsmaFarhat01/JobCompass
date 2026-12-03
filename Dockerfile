FROM python:3.12-slim

WORKDIR /app

# Install packages first so Docker can cache this step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the app code
COPY . .

# Render gives the port in $PORT; 8501 is the local default
CMD streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0