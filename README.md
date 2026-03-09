# Hotspot Manager

A Django-based WiFi hotspot management system designed for MikroTik routers with M-Pesa payment integration.
This project allows users to purchase internet packages through M-Pesa STK Push and automatically receive access to the hotspot.

---

## Features

* User-friendly captive portal interface
* Purchase internet packages
* M-Pesa STK Push payment integration
* Automatic hotspot authentication
* Package management system
* Django backend with API integration
* Designed for MikroTik hotspot environments

---

## Tech Stack

Backend:

* Python
* Django

Frontend:

* HTML
* CSS
* JavaScript

Networking:

* MikroTik RouterOS API

Payments:

* Safaricom M-Pesa STK Push

Version Control:

* Git & GitHub

---

## Project Structure

hotspot_manager/
│
├── manage.py
├── hotspot_manager/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│
├── templates/
│   ├── home.html
│   ├── plans.html
│
├── static/
│   ├── css/
│   ├── js/
│
├── payments/
├── packages/

---

## Installation

1. Clone the repository

git clone https://github.com/mutindadenis/hotspot_manager.git

2. Navigate to the project folder

cd hotspot_manager

3. Create virtual environment

python3 -m venv venv

4. Activate virtual environment

Linux / Mac

source venv/bin/activate

Windows

venv\Scripts\activate

5. Install dependencies

pip install -r requirements.txt

6. Run migrations

python manage.py migrate

7. Start the server

python manage.py runserver

Open browser:

http://127.0.0.1:8000

---

## Future Improvements

* Admin dashboard for monitoring users
* Usage tracking and analytics
* Improved captive portal UI
* Automatic router provisioning
* Multi-router support

---

## Author

Denis Mutinda

GitHub:
https://github.com/mutindadenis

---

## License

This project is for educational and research purposes.
