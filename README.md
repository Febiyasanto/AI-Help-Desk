# NovaDesk – AI Help Desk

NovaDesk is a customer-support management web application built with Python, Flask, SQLite, HTML, CSS, and JavaScript. It combines a support-ticket dashboard with a conversational support assistant.

## Features

- Customer support ticket creation.
- Ticket priority selection.
- Ticket status management: Open, In Progress, and Resolved.
- Dashboard statistics for ticket activity.
- Browser-based support chatbot with local predefined responses.
- Persistent ticket and chat-message storage using SQLite.
- Responsive dashboard layout.
- JSON API endpoints for tickets, statistics, and chat.

## Technology Stack

- Python
- Flask
- SQLite
- HTML5
- CSS3
- JavaScript

## Project Structure

- `app.py` – Flask application and API routes.
- `templates/index.html` – Dashboard interface.
- `static/css/style.css` – Application styling.
- `static/js/app.js` – Frontend interactions.
- `instance/` – Local database storage, excluded from Git.

## Installation

Install Python, create a virtual environment, and install the packages listed in the requirements file.

Run the application with Python and open the local Flask address shown in the terminal.

## API Overview

- `GET /api/tickets` – List support tickets.
- `POST /api/tickets` – Create a support ticket.
- `PATCH /api/tickets/<id>` – Update a ticket status.
- `DELETE /api/tickets/<id>` – Delete a ticket.
- `POST /api/chat` – Send a message to the support assistant.
- `GET /api/history` – Retrieve recent chat messages.
- `GET /api/stats` – Retrieve dashboard statistics.

## Important Note

The included chatbot uses local rule-based responses. It is a working demonstration and does not claim to use a live large language model.

## Future Enhancements

- Secure administrator and customer authentication.
- Email notifications for ticket updates.
- Live AI provider integration.
- Ticket assignment and team roles.
- Customer satisfaction ratings.

## Author

Febiya S Anto
