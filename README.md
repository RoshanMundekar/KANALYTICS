# KANALYTICS

A secure and modern authentication system for the KANALYTICS platform. This Django project features an enterprise-grade responsive UI along with robust backend authentication flows.


---

## Demo Video
Watch here:https://drive.google.com/file/d/1YS55z-eQuooW-k29jH2Zb2rvYjDN8hT1/view?usp=sharing

---


## Core Features
*   **Modern Auth UI:** Beautiful split-screen enterprise layout utilizing Tailwind CSS framework for full responsiveness across devices.
*   **Secure Registration:** Email-based user accounts avoiding traditional usernames as default logins.
*   **OTP Email Verification:** Customized `smtplib` implementation that sends one-time verification passwords reliably to user emails.
*   **Rate Limiting:** Protects endpoints against spam and brute-forcing attacks (`django-ratelimit`).
*   **Django Admin Extension:** Full UI dashboard provided for site admins via Django's default control panel to view, update, verify or delete user profiles directly.

## Getting Started

### Prerequisites
*   Python 3.x
*   Pip, virtualenv/Conda
*   An active `.env` or application configuration with your exact setup overrides (like your `app password` variables).

### Setup Instructions

**1. Clone & Setup:**
```bash
# Verify you are in the project root
cd KANALYTICS

# Install the Python dependencies
pip install -r requirements.txt
```

**2. Make Database Migrations:**
Ensure your local `db.sqlite3` environment is prepped:
```bash
python manage.py makemigrations
python manage.py migrate
```

**3. Initializing an Admin user:**
```bash
python manage.py createsuperuser
```
Follow the prompts in your terminal to define an admin email and password.

**4. Start the Application Server:**
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/api/auth/login/` iteratively to access the authenticated portal or `http://127.0.0.1:8000/admin/` to log into the database master dashboard!
