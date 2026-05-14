# Deployment Guide

## Option 1: GitHub + Render

1. Push the repository to GitHub.
2. Create a Render backend web service from `/backend`.
3. Create a Render frontend static site from `/frontend`.
4. Set `VITE_API_URL` on the frontend to the deployed backend URL.
5. Test uploads, LOE, LOS and report generation.

## Option 2: VPS / Cloud Server

1. Install Docker and Docker Compose.
2. Upload this folder to the server.
3. Run `docker compose up --build -d`.
4. Configure NGINX reverse proxy and SSL.
5. Point your domain to the server.

## Option 3: Enterprise

Recommended services:

- AWS EC2 or Azure App Service for backend
- AWS RDS or Azure PostgreSQL for database
- S3 or Azure Blob Storage for reports and uploaded files
- Cloudflare WAF and SSL
- Sentry/Grafana for monitoring
