# Axesibility – Website Accessibility Scanner

## Project Overview

Axesibility is a web based accessibility evaluation tool that was developed as part of the ITC4879 Capstone Project. The application scans websites against WCAG 2.2 guidelines by the use of an automated accessibility testing system.

The main purpose is to help developers, designers and students to identify accessibility issues, understand their severity and monitor accessibility improvements over time.

## Features

- Automated website accessibility scanning.
- Colour coded accessibility findings.
- Accessibility recommendations and guidance.
- Manual review recommendations.
- PDF report generation.
- User registration and authentication.
- Guest scanning without an account.
- Personal scan history.
- Comparison of previous scaned website.
- Accessibility progress charts.
- Automatic transfer of guest scans after registration.
- URL validation and scan rate limiting.

## Technologies Used

| Technology | Purpose |
-------------------------------------
| Python | Backend programming |
| Django | Web application framework |
| HTML | Website structure |
| CSS | Styling and responsive design |
| JavaScript | Interactive functionality and charts |
| Playwright | Browser automation |
| axe-core | Automated accessibility evaluation |
| ReportLab | PDF report generation |
| SQLite | Database management |
| WhiteNoise | Static file management |
| Waitress | Local production style server |

## Installation

### 1. Create a virtual environment

powershell python -m venv .venv

### 2. Activate the virtual environment

Windows: powershell .venv\Scripts\Activate.ps1

Linux or macOS: bash source .venv/bin/activate

### 3. Install dependencies

bash python -m pip install -r requirements.txt

### 4. Install Chromium

bash python -m playwright install chromium

### 5. Enable development mode

Windows PowerShell: powershell $env:DJANGO_DEBUG = "True"

Linux or macOS: bash export DJANGO_DEBUG=True

### 6. Configure the database

bash
python manage.py migrate
python manage.py createcachetable

### 7. Collect static files

bash
python manage.py collectstatic --noinput

### 8. Start the application

bash
python manage.py runserver

Open the this address in a web browser:

http://127.0.0.1:8000/

## Testing

Run the automated test suite using:

bash python manage.py test

The application has 59 automated tests covering functionality, accessibility, security restrictions, authentication, scan ownership, PDF generation, rate limiting and scan comparison.

## Production Configuration

Production environments needs appropriate configuration of the following environment variables:

- `DJANGO_DEBUG`
- `DJANGO_SECRET_KEY`
- `DJANGO_ALLOWED_HOSTS`

Production debugging must remain disabled, and secret keys must not be committed to the repository.

## Known Limitations

- Automated testing cannot guarantee complete WCAG 2.2 compliance.
- Certain accessibility requirements require manual evaluation.
- Website redirects and network restrictions may affect scanning compatibility.
- Accessibility scans are performed synchronously.
- Application-level URL validation does not provide complete protection against DNS rebinding and SSRF attacks.
- Additional browser isolation and network-level restrictions are required before unrestricted public deployment.

## Future Improvements

- Asynchronous accessibility scanning.
- Real-time scan progress tracking.
- Improved browser and network isolation.
- Enhanced rate limiting for concurrent requests.
- Expanded manual accessibility evaluation features.

## Project Information

Project: Axesibility – Website Accessibility Scanner
Developer: Achillefs Pavlos Spanoudis
Supervisor: Dr. V. Stefanou
Course: ITC4879 – Capstone Project
Institution: Deree – The American College of Greece
Semester: Fall 2026