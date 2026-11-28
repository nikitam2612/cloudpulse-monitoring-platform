# CloudPulse — Cloud Monitoring & Intelligent Incident Detection Platform

CloudPulse is a cloud monitoring and incident intelligence platform designed to collect telemetry metrics and application logs from simulated microservices, identify abnormal service behavior, and help developers investigate incidents.

## Project Overview

CloudPulse simulates an enterprise environment containing three independent services:

- Order Service
- Payment Service
- Inventory Service

The platform collects service metrics such as CPU usage, memory utilization, response latency, error rates, and service health.

It processes telemetry data, detects abnormal behavior, generates incidents, and presents monitoring information through a developer dashboard.

## Planned Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, JavaScript |
| API Gateway | Node.js, Express |
| Telemetry API | Python, FastAPI |
| Analytics | Python, scikit-learn |
| SQL Database | PostgreSQL |
| NoSQL Database | MongoDB |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, Jest, Supertest |
| CI/CD | GitHub Actions |
| Cloud | AWS EC2 |
| Version Control | Git, GitHub |

## Planned Architecture

```text
Developer
    |
React Monitoring Dashboard
    |
Node.js / Express API Gateway
    |
    +------------------------+
    |                        |
Python FastAPI          Incident Management
Telemetry Service       Service
    |                        |
MongoDB                 PostgreSQL
    |
Analytics and Anomaly Detection
    |
Automated Incident Generation


Now close the PowerShell command by typing this on a new line, starting at the very beginning of the line:

```powershell
