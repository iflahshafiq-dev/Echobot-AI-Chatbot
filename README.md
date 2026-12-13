
# 🤖 Echobot – AI-Powered Customer Support Chatbot

## Project Overview

Echobot is a full-stack web application designed to help businesses provide automated customer support through an AI-powered chatbot.

The platform allows business owners to create an account, configure their business information, and build a customized knowledge base. The chatbot uses Google Gemini API to understand customer questions and generate relevant responses based on the information provided by the business owner.

The application follows a three-tier architecture to maintain separation between the user interface, application logic, and database.

## Project Objectives

- Automate responses to common customer inquiries.
- Provide a simple business configuration dashboard.
- Generate business-specific responses using AI.
- Maintain user accounts and business information securely.
- Reduce the need for manual customer support.
- Develop a maintainable full-stack web application.

## Key Features

- User registration and login
- Session-based authentication
- Password hashing
- Business configuration dashboard
- Custom AI knowledge base
- Google Gemini AI integration
- Interactive chatbot interface
- Persistent business information
- PDF and TXT document upload support
- Subscription plan interface
- Monthly usage tracking structure
- Contact and support interface

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | HTML, CSS, JavaScript |
| Template Engine | Jinja2 |
| Backend | Python 3.12, Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Password Security | Werkzeug |
| AI Integration | Google Gemini API |
| AI SDK | Google GenAI |
| Document Processing | pypdf |
| Payment Integration | Stripe |
| Version Control | Git and GitHub |

## System Architecture

Echobot follows a three-tier architecture:

### Tier 1 – Presentation Layer

Provides the user interface using HTML, CSS, JavaScript, and Jinja2 templates. It includes registration, login, dashboard, and chatbot pages.

### Tier 2 – Application Layer

Uses Python Flask to handle authentication, business logic, user requests, document processing, and communication with the Gemini API.

### Tier 3 – Data Layer

Uses SQLite and SQLAlchemy to manage user accounts, business information, chatbot knowledge, subscription details, and usage records.

## Database Design

The application uses two main relational database entities:

- Users: Stores account credentials and subscription information.
- Businesses: Stores business details, knowledge base, monthly usage, and integration keys.

The database follows a one-to-many relationship between Users and Businesses.

## Project Structure

    Echobot/
    ├── static/
    ├── templates/
    ├── app.py
    ├── auth.py
    ├── ai.py
    ├── chat.py
    ├── models.py
    ├── knowledge.txt
    ├── requirements.txt
    ├── .gitignore
    ├── .env.example
    └── README.md

## Installation and Setup

### Prerequisites

- Python 3.12
- Internet connection
- A valid Google Gemini API key

### Step 1: Create a Virtual Environment

    python -m venv venv

### Step 2: Activate the Virtual Environment

For Windows:

    venv\Scripts\activate

### Step 3: Install Dependencies

    pip install -r requirements.txt

### Step 4: Configure Environment Variables

Set your Gemini API key:

    set "GEMINI_API_KEY=YOUR_API_KEY"

Set a private Flask application secret:

    set "FLASK_SECRET_KEY=YOUR_RANDOM_SECRET"

Configure additional environment variables listed
in .env.example if required.

Never publish real API keys or passwords.

### Step 5: Run the Application

    python app.py

### Step 6: Open the Application

Open the following address in your browser:

    http://127.0.0.1:5000

The SQLite database tables are initialized by the
application during startup.

## How to Use Echobot

1. Register a new user account.
2. Log in to the application.
3. Open the business dashboard.
4. Enter your business name and relevant details.
5. Add information to the AI knowledge base.
6. Save the business configuration.
7. Select Try Chatbot.
8. Ask questions related to the configured business.

## AI Integration

Echobot uses Google Gemini API to generate intelligent
responses based on business-specific information.

The application sends the saved business knowledge
and customer question to Gemini through the backend.
The generated response is then displayed in the
chat interface.

This approach allows businesses to customize chatbot
responses without training a separate AI model.

## Current Development Status

The local prototype supports user registration,
login, business configuration, knowledge base
management, and AI-generated chatbot responses.

The following components are planned or require
further implementation and testing:

- Swagger and OpenAPI documentation
- Docker containerization
- Cloud deployment
- Document upload verification
- Website widget integration
- Stripe payment testing
- API key generation and usage control

## Academic Project

University: Iqra University

Department: Faculty of Engineering Sciences and Technology

Program: BS Computer Science

Course: Web Engineering

Project Type: Complex Computing Problem (CCP)

Submitted To: Sir Syed Saad Luqman

## Project Team

| Group Member | Registration ID |
|--------------|-----------------|
| Iflah Shafiq | 64359 |
| Muhammad Afrasiyab Dogar | 64584 |
| Sameer Shayan | 67300 |
| Mohib Uddin Siddiqui | 62464 |

## Conclusion

Echobot demonstrates how artificial intelligence
can be integrated into a full-stack web application
to provide customized customer support.

The project combines web development, relational
database management, authentication, and AI
integration within a structured application.

---

Developed as an academic project at Iqra University.
