# Transaction Webhook Processing Service

A production-style webhook processing system built using Flask, PostgreSQL, Redis, and RQ, deployed on Railway.

## Base URL
```bash
https://confluencr-task-production.up.railway.app
```

## Architecture Overview
```bash
External Client
      |
POST /v1/webhooks/transactions
      |
Flask API
  - Validate payload
  - Insert transaction (PROCESSING)
  - Enqueue job to Redis
      |
Return 202 immediately

Redis Queue
      |
RQ Worker
  - Simulate 30s processing
  - Update transaction → PROCESSED
```

## Immediate Webhook Acknowledgement
Webhook endpoint:

- Inserts transaction with PROCESSING status
- Enqueues background job
- Returns 202 Accepted immediately
- No blocking operations

This will have <500ms response time.

## Background Processing
Handled by Redis Queue (RQ) worker:

- Simulates 30-second external API call
- Updates transaction status to PROCESSED
- Stores processed_at timestamp

Worker runs as a separate service in Railway.

## Idempotency
Idempotency is enforced at database level
```sql
transaction_id UNIQUE
```
If duplicate webhook is received:

- Database raises integrity error
- API rolls back transaction
- Returns 202 without duplicate processing

This will have exactly-once processing.

## API Endpoints
### Health checks
```bash
GET /
```
Response
```json
{
  "status": "HEALTHY",
  "current_time": "2026-02-20T12:00:00Z"
}
```

### Webhook Endpoint
```bash
POST /v1/webhooks/transactions
```

Request body
```json
{
  "transaction_id": "txn_abc123",
  "source_account": "acc_user_789",
  "destination_account": "acc_merchant_456",
  "amount": 1500,
  "currency": "INR"
}
```

Response
```bash
202 Accepted
```

### Get Transaction Status
```bash
GET /v1/transactions/{transaction_id}
```

Response
```json
{
  "transaction_id": "txn_abc123",
  "source_account": "acc_user_789",
  "destination_account": "acc_merchant_456",
  "amount": 1500,
  "currency": "INR",
  "status": "PROCESSED",
  "created_at": "2026-02-20T12:00:00Z",
  "processed_at": "2026-02-20T12:00:30Z"
}
```

## Testing
A reusable test script is included.
```bash
python test_service.py
```

## Local development

Using docker

```bash
docker-compose up --build
```

Services:

- Flask API
- Redis
- PostgreSQL
- RQ Worker

## Cold Start Note

**Services deployed in Railway enter an idle state after inactivity. The first request after idle may experience a short delay due to container startup that is cold start.**

**Because of this, the first test run may fail due to startup latency and subsequent runs typically pass once services are active**