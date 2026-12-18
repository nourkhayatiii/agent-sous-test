FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent_sous_test agent_sous_test
COPY documents documents
RUN useradd --create-home agent
USER agent
EXPOSE 8000
CMD ["uvicorn", "agent_sous_test.api:app", "--host", "0.0.0.0", "--port", "8000"]
