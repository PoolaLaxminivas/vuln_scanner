# Vulnerability Testing & Security Assessment System

A full-stack cybersecurity platform built with FastAPI, React, and PostgreSQL. Automates vulnerability scanning, threat detection, risk scoring, and security reporting.

## Prerequisites
- Python 3.11+
- Node.js 18+
- Docker and Docker Compose
- Nmap, Nikto (installed inside Docker container)

## Setup Instructions

1. Clone the repository and navigate to the project root:
   ```bash
   cd vuln_scanner
   ```
2. Review `.env` variables if needed.
3. Start the application stack:
   ```bash
   docker-compose up --build
   ```
4. Access the API at [http://localhost:8000/docs](http://localhost:8000/docs)
5. Access the Web UI at [http://localhost:3000](http://localhost:3000)

## Initial Use
Create an admin user through the backend API or register as an analyst via the frontend. (Default registration creates a `security_analyst` role).
