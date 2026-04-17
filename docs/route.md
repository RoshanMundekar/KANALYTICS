# KANALYTICS - Project Documentation

This document serves as the central documentation for the KANALYTICS project architecture, detailing the codebase structure, REST API endpoint mappings, and visual flow of the authentication process.

---

## 1. Project Structure

The codebase follows a standard Django application architecture, organized to separate frontend rendering views from REST API data models.

```text
KANALYTICS/
│
├── accounts/                  # Main Authentication & User App
│   ├── api/                   # REST API Logic
│   │   ├── serializers.py     # Data validation & JSON formatting
│   │   ├── urls.py            # API routing maps (/api/auth/*)
│   │   └── views.py           # API Controller logic & Rate Limiting
│   ├── migrations/            # Auto-generated database schemas
│   ├── admin.py               # Django Admin dashboard configuration
│   ├── models.py              # Database Tables (User, OTPVerification)
│   ├── urls.py                # Frontend template routing maps (/*)
│   ├── utils.py               # Helper scripts (SMTP Email Sender)
│   └── views.py               # Frontend UI Controller logic
│
├── docs/                      # Documentation Folder
│   └── route.md               # (You are here)
│
├── kanalytics/                # Core Django Settings Module
│   ├── asgi.py / wsgi.py      # Entrypoints for the web server
│   ├── settings.py            # Global project config & DB Setup
│   └── urls.py                # Root router (connects 'accounts' to root)
│
├── static/                    # Frontend Assets (img, custom CSS)
│
└── templates/
    └── accounts/              # Frontend HTML views (Tailwind CSS)
        ├── base.html          # Split-screen responsive layout wrapper
        ├── dashboard.html     # Auth-protected member area
        ├── login.html         # Login page UI
        ├── register.html      # Registration page UI
        └── verify_otp.html    # OTP Email verification UI
```

---

## 2. API Endpoints & Functions

The system exposes secure Endpoints utilizing modern **djangorestframework** and **simplejwt**.

### Core Frontend Routes (`accounts/urls.py`)
These are standard browser endpoints that render the Tailwind-powered HTML files.

| Endpoint | HTTP Method | Function / Controller | Description |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | `HomeView` | Renders the landing page. |
| `/register/` | `GET, POST` | `RegisterView` | Displays registration template. Handles HTML form submission to create an unverified identity. |
| `/verify-otp/` | `GET, POST` | `VerifyOTPView` | Displays OTP form. Handles checking the 6-digit code against the DB. |
| `/login/` | `GET, POST` | `LoginView` | Starts a Django server session if the email/password is valid. |
| `/logout/` | `POST` | `LogoutView` | Destroys the Django user session. |
| `/dashboard/` | `GET` | `DashboardView` | Protected HTML view. Displays user data, verification badges, and token hints. |

### REST API Routes (`accounts/api/urls.py`)
These routes are for Mobile apps, external clients, or frontend JS frameworks to consume JSON data.

| Endpoint | HTTP Method | Function / Controller | Description |
| :--- | :--- | :--- | :--- |
| `/api/auth/register/` | `POST` | `RegisterAPIView` | Takes JSON (email, username, password). Creates user, generates an OTP, and dispatches the OTP via the custom SMTP utility (`send_otp_email`). |
| `/api/auth/verify-otp/` | `POST` | `VerifyOTPAPIView` | Takes JSON (email, OTP). Validates OTP to verify the user account. **Returns fresh JWT pair (`access` / `refresh`)**. |
| `/api/auth/login/` | `POST` | `LoginAPIView` | Validates email/password credentials and issues JWT Tokens. Rate-limited to prevent brute-force attacks. |
| `/api/auth/logout/` | `POST` | `LogoutAPIView` | Accepts the `refresh` token in JSON format and securely blacklists it to cleanly sever the active session. |
| `/api/auth/token/refresh/` | `POST` | `TokenRefreshView` | Takes a valid, unexpired `refresh` token to issue a fresh, short-lived `access` token. |
| `/api/auth/me/` | `GET` | `ProfileAPIView` | Used to validate JWTs. Returns the signed-in user's JSON details (Email, User ID, auth state). |

---

## 3. Account Authentication Flow

Below is the visual flow of a user registering and accessing the secure dashboard, detailing how the functions and views collaborate.

```mermaid
sequenceDiagram
    actor Developer/User
    participant UI as Frontend App
    participant API as /api/auth/ (DRF)
    participant DB as SQLite DB
    participant Mail as SMTP Setup

    %% REGISTRATION FLOW
    Note over Developer/User, API: 1. Registration Process
    Developer/User->>UI: Fills Registration Form
    UI->>API: POST /api/auth/register/
    API->>DB: create User (is_verified=False)
    API->>DB: create OTPVerification Object
    API->>Mail: send_otp_email(user, OTP)
    Mail-->>Developer/User: Delivers 6-digit OTP Email
    API-->>UI: 201 Created (Redirect to Verification)

    %% VERIFICATION FLOW
    Note over Developer/User, API: 2. Verification Process
    Developer/User->>UI: Enters 6-digit OTP
    UI->>API: POST /api/auth/verify-otp/
    API->>DB: check OTP against Hash
    API->>DB: Set User is_verified=True, OTP is_used=True
    API-->>UI: 200 OK (Returns 🔑 JWT Access + Refresh Tokens)
    UI-->>Developer/User: "Email verified successfully"

    %% LOGIN FLOW
    Note over Developer/User, API: 3. Session Usage & Login
    Developer/User->>API: POST /api/auth/login/
    API-->>UI: 200 OK (Returns 🔑 JWT Tokens)
    
    UI->>API: GET /api/auth/me/ (Headers: Bearer <Access Token>)
    API-->>UI: Returns User Profile JSON
    UI-->>Developer/User: Shows Dashboard UI
```
