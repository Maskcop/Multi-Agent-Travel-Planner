FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY custom_weather_mcp_server.py .

EXPOSE 8002

CMD ["python", "custom_weather_mcp_server.py"]