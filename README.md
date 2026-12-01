# Shared-GPU-Job-Broker-Keysight

## Run tests locally
pytest -v

## Build and start with Docker Compose
docker compose up --build -d

## Check health and Swagger UI
curl http://localhost:5000/healthz

### Open http://localhost:5000/swagger-ui in your browser

## Flow Diagram
![GPU Job Broker flowchat](images/GPU_Job_Broker_Flowchart.png)
