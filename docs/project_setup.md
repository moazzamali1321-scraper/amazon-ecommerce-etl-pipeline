# Project Setup Guide

## 1. Project Overview

This guide explains how to configure and run the Amazon E-commerce ETL Pipeline.

The project uses Docker, Apache Airflow, Python, Selenium, and PostgreSQL to extract, transform, validate, and store product data from Amazon USA.

## 2. Prerequisites

Install the following tools before setting up the project:

| Tool | Purpose |
|---|---|
| Python | Application development and ETL processing |
| Docker Desktop | Runs the application services in containers |
| Docker Compose | Manages multiple Docker services |
| Git | Source code version control |
| PyCharm or VS Code | Code editing and development |
| WSL 2 | Linux environment required by Docker Desktop on Windows |

## 3. Clone the Repository

Clone the project from GitHub:

```bash
git clone <https://github.com/moazzamali1321-scraper/amazon-ecommerce-etl-pipeline.git>
```

Navigate to the project directory:

```bash
cd airflow-etl-pipeline
```

## 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the environment variables required by your Docker Compose configuration and database connection.

Example:

```env
POSTGRES_USER=airflow
POSTGRES_PASSWORD=your_password
POSTGRES_DB=airflow_meta
```

**Important:** Use your own secure password. Never commit the `.env` file or database credentials to GitHub.

The application database connection settings should also match the configuration used by the project.

## 5. Install Python Dependencies

If you want to work with the Python code locally, create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## 6. Start Docker Services

Make sure Docker Desktop is running.

From the project root directory, start the services:

```bash
docker compose up -d
```

Check running containers:

```bash
docker compose ps
```

The Docker Compose configuration manages the Airflow, PostgreSQL, and Selenium services required by the pipeline.

## 7. Access Apache Airflow

Open the Airflow web interface in your browser using the port configured in `docker-compose.yaml`.

Locate the DAG:

```text
amazon_water_bottles_etl
```

Enable the DAG if necessary and trigger it manually.

The DAG invokes the Python ETL pipeline.

## 8. Monitor Pipeline Execution

Use the Airflow interface to:

- Monitor DAG execution.
- View task status.
- Inspect task logs.
- Identify extraction or loading failures.

The pipeline also records execution information in the PostgreSQL `etl_run_logs` table.

## 9. Database

The project uses PostgreSQL to store:

- Product information.
- Product image URLs.
- Product price history.
- ETL execution logs.

The database connection configuration is maintained in the project's database module and environment configuration.

## 10. Stop Docker Services

To stop the running services:

```bash
docker compose down
```

To stop services and remove their persistent volumes, use:

```bash
docker compose down -v
```

**Warning:** The second command removes Docker volumes and can delete stored database data. Use it only when you intentionally want to reset the environment.

## 11. Important Notes

- Keep credentials in `.env`.
- Do not commit sensitive information to GitHub.
- Ensure Docker Desktop is running before starting the pipeline.
- Make sure the input product-links file is available in the expected project directory.
- The pipeline depends on Amazon page availability and website behavior, so extraction failures can occur.
- Check Airflow task logs when investigating execution failures.

