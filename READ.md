# Iveda Assignment

Three-part assignment covering
service monitoring with a REST API
Python data analysis
and Ansible-based service management.

---

## Prerequisites

| Tool                    | Version                |
| ----------------------- | ---------------------- |
| Python                  | 3.9+                   |
| Docker & Docker Compose | 24+                    |
| Ansible                 | 2.14+ (for Question 3) |
| pip                     | latest                 |

---

## Setup

### 1. Clone / enter the project directory

```bash
cd Iveda_assignment
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
pip install pandas   # needed for Question 2
```

### 3. Start all Docker services

```bash
docker compose up -d
```

This starts: **Elasticsearch** (9200), **httpd** (80), **RabbitMQ** (5672 / 15672), **PostgreSQL** (5432), and three RHEL-like containers for Ansible testing (SSH on 2201–2203).

Wait ~15 seconds for Elasticsearch to become ready before running the API.

---

## Question 1 — Service Monitoring with a REST API

### Step 1: Run the monitor script

Checks each service's port reachability and writes a JSON status file per service under `service_status/`.

```bash
python monitor_services.py
```

To target the RHEL Docker containers instead of local services:

```bash
SERVICES_CONFIG=services_config_rhel.json python monitor_services.py
```

### Step 2: Start the Flask REST API

```bash
python app.py
```

The API listens on **http://localhost:6000**.

### Step 3: Load monitor results into the API

```bash
for f in service_status/*.json; do
  curl -s -X POST http://localhost:6000/add \
       -H "Content-Type: application/json" \
       -d @"$f"
  echo
done
```

### API endpoints

| Method | Endpoint                      | Description                    |
| ------ | ----------------------------- | ------------------------------ |
| `POST` | `/add`                        | Add a service status record    |
| `GET`  | `/healthcheck`                | Latest status for all services |
| `GET`  | `/healthcheck/<service_name>` | Latest status for one service  |

**Example — add a record manually:**

```bash
curl -X POST http://localhost:6000/add \
  -H "Content-Type: application/json" \
  -d '{"service_name": "httpd", "service_status": "UP", "host_name": "localhost"}'
```

**Example — check all services:**

```bash
curl http://localhost:6000/healthcheck
```

**Example — check one service:**

```bash
curl http://localhost:6000/healthcheck/postgres
```

### Postman Collection

A ready-to-use Postman collection is included at `postman_collection.json`.

**Import steps:**

1. Open Postman.
2. Click **Import** (top-left).
3. Select `postman_collection.json` from the project directory.
4. The collection **Service Status API** will appear with three pre-configured requests.

**Collection variable:**

| Variable   | Default value           | Description              |
| ---------- | ----------------------- | ------------------------ |
| `base_url` | `http://localhost:6000` | Base URL of the Flask API |

To point the collection at a different host, edit the `base_url` variable under the collection's **Variables** tab in Postman.

**Included requests:**

| Name                          | Method | URL                              |
| ----------------------------- | ------ | -------------------------------- |
| Add Service Status            | POST   | `{{base_url}}/add`               |
| Get All Service Healthchecks  | GET    | `{{base_url}}/healthcheck`       |
| Get Single Service Healthcheck| GET    | `{{base_url}}/healthcheck/postgres` |

Each request includes example responses for the success and error cases.

---

## Question 2 — Python Data Analysis

Reads `assignment_data.csv`, computes the average price per square foot across all valid listings, and writes all properties below that average to `below_avg_price_per_sqft.csv`.

```bash
python filter_below_avg_price_per_sqft.py
```

Output:

- `below_avg_price_per_sqft.csv` — filtered dataset

---

## Question 3 — Ansible-based Service Management

The playbook (`ansible/playbook.yml`) targets the three RHEL-like Docker containers and supports three actions.

> **Prerequisite:** Docker containers must be running (`docker compose up -d`) and the Flask API must be running (`python app.py`) for `check-status` to work.

```bash
cd ansible
```

### Verify service installation

```bash
ansible-playbook -i inventory.ini playbook.yml -e "action=verify_install"
```

Reports whether httpd, rabbitmq-server, and postgresql are installed on their respective hosts.

### Check disk usage

```bash
ansible-playbook -i inventory.ini playbook.yml -e "action=check-disk"
```

Checks disk usage on all hosts and alerts (debug + email) if any mount exceeds 80%.

### Check service statuses via the REST API

```bash
ansible-playbook -i inventory.ini playbook.yml -e "action=check-status"
```

Queries `http://localhost:6000/healthcheck` and prints the status of every service, highlighting any that are DOWN.

---

## Project Structure

```
Iveda_assignment/
├── monitor_services.py                  # Question 1 monitor script
├── app.py                               # Question 1 Flask REST API
├── assignment_data.csv                  # Input dataset (Question 2)
├── filter_below_avg_price_per_sqft.py  # Question 2 script
├── below_avg_price_per_sqft.csv        # Question 2 output (generated)
├── services_config.json                 # Monitor config — local Docker services
├── services_config_docker.json          # Monitor config — Docker RHEL containers
├── services_config_rhel.json            # Monitor config — RHEL hosts
├── service_status/                      # Monitor JSON output (generated)
├── requirements.txt                     # Python dependencies
├── docker-compose.yml                   # All Docker services
└── ansible/
    ├── inventory.ini                    # Ansible inventory
    └── playbook.yml                     # Question 3 playbook
```
