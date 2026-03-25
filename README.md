# JSON API Mocker 🎭

Spin up a fake REST API from a JSON file in 10 seconds. Perfect for frontend development, testing, and prototyping.

## Why?

- Frontend team waiting for backend? Mock it.
- Writing tests? Don't hit the real API.
- Building a demo? Fake the data.

## Quick Start

```bash
git clone https://github.com/spinov001-art/json-api-mocker
cd json-api-mocker
pip install flask

# Create your data
cat > data.json << 'DATA'
{
  "users": [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"}
  ],
  "posts": [
    {"id": 1, "userId": 1, "title": "Hello World", "body": "My first post"},
    {"id": 2, "userId": 2, "title": "Python Tips", "body": "Use list comprehensions"}
  ]
}
DATA

# Start the mock API
python mocker.py --data data.json --port 3000
```

Now you have:
- `GET /users` → all users
- `GET /users/1` → user by ID
- `POST /users` → create user
- `PUT /users/1` → update user
- `DELETE /users/1` → delete user
- Same for `/posts` and any other key in your JSON

## Features

| Feature | Description |
|---------|-------------|
| Auto CRUD | GET, POST, PUT, DELETE for every collection |
| Filtering | `GET /users?name=Alice` filters by field |
| Pagination | `GET /users?_page=1&_limit=10` |
| Sorting | `GET /users?_sort=name&_order=asc` |
| Search | `GET /users?q=alice` full-text search |
| Delay | `--delay 500` simulate slow API (ms) |
| CORS | Enabled by default |
| Auto-ID | POST auto-generates IDs |
| Persistence | Changes saved back to JSON file |

## Advanced Usage

```bash
# Simulate slow API (500ms delay)
python mocker.py --data data.json --delay 500

# Custom port
python mocker.py --data data.json --port 8080

# Read-only mode (no POST/PUT/DELETE)
python mocker.py --data data.json --readonly

# Watch mode (reload when data.json changes)
python mocker.py --data data.json --watch
```

## Use with Frontend

```javascript
// React/Vue/Angular — just point to localhost:3000
const API = 'http://localhost:3000';

// Fetch users
const users = await fetch(`${API}/users`).then(r => r.json());

// Create user
await fetch(`${API}/users`, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({name: 'Charlie', email: 'charlie@test.com'})
});
```

## Related

- [Awesome Free APIs 2026](https://github.com/spinov001-art/awesome-free-apis-2026) — 300+ free APIs
- [API Vulnerability Scanner](https://github.com/spinov001-art/api-vulnerability-scanner) — Security testing
- [API Rate Limit Tester](https://github.com/spinov001-art/api-rate-limit-tester) — Rate limit analysis

## License

MIT
