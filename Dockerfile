FROM python:3.12-alpine
WORKDIR /app
COPY agent.py .
EXPOSE 8080
CMD ["python", "agent.py"]
