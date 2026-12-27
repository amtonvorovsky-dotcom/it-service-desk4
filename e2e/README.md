# Browser checks
Start the full application with MySQL before running these tests.
Use a dedicated demo environment: the CRUD scenario creates and removes a test ticket.
From e2e: npm ci; npx playwright install chromium; npm test.
Default target: http://localhost:4200. Override with BASE_URL if needed.
No mock database is used by the CRUD scenario. A separate test intentionally aborts
an HTTP request to verify the error message and retry button.
