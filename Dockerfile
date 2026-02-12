FROM python:3.12-alpine
WORKDIR /app
COPY vlinder.py .
COPY agent.py .
EXPOSE 8080
CMD ["python", "agent.py"]
