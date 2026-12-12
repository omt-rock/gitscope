# GitScope 🔍

**GitScope** is a GitHub Profile and Repository Analytics Dashboard that helps developers explore GitHub profiles, analyze public repositories, and visualize development activity through a clean, interactive interface.

Enter any GitHub username to retrieve profile information, repository statistics, programming language distribution, and other useful insights.

## 🌐 Live Demo

**Explore GitScope:** https://gitscope-app.netlify.app/

**Backend API Documentation:** https://gitscope-api-6jrr.onrender.com/docs

**GitHub Repository:** https://github.com/omt-rock/gitscope

## ✨ Features

- **GitHub Profile Search:** Explore public GitHub profiles using a username.
- **Profile Overview:** View profile information, followers, following, and public repositories.
- **Repository Analytics:** Analyze repository statistics, stars, forks, and programming languages.
- **Language Distribution:** Visualize programming language usage through interactive charts.
- **Data Export:** Download profile and repository information in JSON and XML formats.
- **SQLite Caching:** Cache GitHub API responses to reduce unnecessary requests.
- **Input Validation:** Validate GitHub usernames before processing requests.
- **Error Handling:** Handle API errors, rate limits, connection failures, and timeouts.
- **Responsive Interface:** Access the dashboard across desktop and mobile devices.

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript
- Chart.js

### Backend
- Python
- FastAPI
- HTTPX
- Uvicorn

### Database
- SQLite

### APIs & Data Formats
- GitHub REST API
- JSON
- XML

### Testing
- Pytest
- Mock-based API testing

## 🏗️ Project Architecture

GitScope follows a frontend-backend architecture.

- **Frontend:** Provides the user interface, handles username searches, displays analytics, and manages data exports.
- **Backend:** Uses FastAPI to expose REST API endpoints and process frontend requests.
- **GitHub REST API:** Supplies public profile and repository information.
- **SQLite:** Stores cached API responses to reduce repeated GitHub API requests.

### Project Structure

```text
gitscope/
│
├── backend/
│   ├── app/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── assets/
│   ├── css/
│   ├── js/
│   └── index.html
│
├── screenshots/
│   ├── dashboard.png
│   └── analytics.png
│
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

## 🚀 Installation & Setup

Follow these steps to run GitScope locally.

### 1. Clone the Repository

```bash
git clone https://github.com/omt-rock/gitscope.git
cd gitscope
```

### 2. Create a Virtual Environment

```bash
py -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your GitHub personal access token:

```env
GITHUB_TOKEN=your_github_token_here
```

A GitHub token is optional, but using one provides a higher API rate limit.

### 5. Start the Backend Server

From the `backend` directory, run:

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

### 6. Open the Frontend

Open `frontend/index.html` using the VS Code Live Server extension.

The frontend should run on port `5500` or `5501`, which are configured in the backend's CORS settings.

### 7. Explore the API Documentation

Once the backend is running, visit:

`http://127.0.0.1:8000/docs`

## 📡 API Documentation

GitScope provides REST API endpoints through FastAPI.

**Production Base URL:**

`https://gitscope-api-6jrr.onrender.com`

**Local Base URL:**

`http://127.0.0.1:8000`

**Interactive API Documentation:**

https://gitscope-api-6jrr.onrender.com/docs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/profile/{username}` | Fetch GitHub profile information |
| GET | `/api/repositories/{username}` | Fetch public repositories |
| GET | `/api/export/{username}/json` | Export profile and repository data as JSON |
| GET | `/api/export/{username}/xml` | Export profile and repository data as XML |

### Example Requests

Fetch a GitHub profile:

```http
GET /api/profile/torvalds
```

Fetch repositories:

```http
GET /api/repositories/torvalds
```

Download JSON:

```http
GET /api/export/torvalds/json
```

Download XML:

```http
GET /api/export/torvalds/xml
```

### Additional Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Backend health check |
| GET | `/docs` | Interactive Swagger API documentation |

### Response Format

Profile and repository endpoints return JSON responses.

Example profile response:

```json
{
    "success": true,
    "data": {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }
}
```

*The example above is simplified; actual responses contain additional GitHub profile information.*

## 🧪 Testing

GitScope uses **Pytest** to verify backend functionality and reliability.

The test suite covers:

- GitHub API service functionality.
- SQLite cache operations.
- Successful profile and repository requests.
- GitHub API error handling.
- Rate-limit responses.
- Connection failures and request timeouts.
- Invalid API responses.
- FastAPI application and endpoint behavior.

### Run Tests

Navigate to the backend directory:

```bash
cd backend
```

Run the complete test suite:

```bash
pytest -v
```

All 29 automated tests are currently passing.

## 📸 Screenshots

### Dashboard Overview

![GitScope Dashboard](https://raw.githubusercontent.com/omt-rock/gitscope/main/screenshots/dashboard.png)

### Repository Analytics

![GitScope Analytics](https://raw.githubusercontent.com/omt-rock/gitscope/main/screenshots/analytics.png)

## 📄 License

This project is licensed under the [MIT License](LICENSE).