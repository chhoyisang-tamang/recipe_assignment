# 🍽️ FlavourShare

> A community recipe sharing web application built with Flask, SQLite, and a fully custom responsive front-end.

---

## 📋 Table of Contents

- [About](#about)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Screenshots](#screenshots)
- [Live Demo](#live-demo)

---

## About

FlavourShare is a multi-user recipe sharing platform where registered users can publish and manage personal recipe collections, track cooking skills and kitchen equipment, and explore dishes from the community.

Built as a college web development project to demonstrate full-stack development with Python, Flask, and SQLite.

---

## Features

- 🔐 Secure user registration and login (Werkzeug PBKDF2-SHA256 password hashing)
- 📖 Full recipe CRUD — create, view, edit, delete
- 🖼️ Recipe image URL with live preview
- 🔒 Public / private recipe toggle
- 🔍 Explore page with category, difficulty, sort, and live keyword search
- 👨‍🍳 Public chef profiles at `/chef/<id>`
- 🏆 Cooking skills tracker with proficiency levels
- 🔧 Kitchen equipment tracker with emoji icons
- 📱 Fully responsive — desktop, tablet, and mobile
- 💬 Flash notification system (success, danger, warning, info)

---

## Tech Stack

| Layer      | Technology                | Version  |
| ---------- | ------------------------- | -------- |
| Backend    | Python / Flask            | 3.0.0    |
| Database   | SQLite + Flask-SQLAlchemy | 3.1.1    |
| Auth       | Werkzeug (PBKDF2-SHA256)  | 3.0.1    |
| Templating | Jinja2                    | Built-in |
| Layout     | Bootstrap Grid (CDN)      | 5.3.0    |
| Icons      | Bootstrap Icons (CDN)     | 1.11.0   |
| Fonts      | Google Fonts (CDN)        | —        |
| Frontend   | Vanilla JavaScript (ES6+) | —        |
| Hosting    | PythonAnywhere            | —        |

---

## Project Structure

```
flavourshare/
│
├── app.py                   # Main Flask app — models, routes, config
├── requirements.txt         # Python dependencies
├── .gitignore               # Ignores venv/, *.db, __pycache__/
│
├── templates/
│   ├── base.html            # Master layout — navbar, flash, footer
│   ├── home.html            # Landing page
│   ├── explore.html         # Recipe browser with filters
│   ├── view_recipe.html     # Full recipe detail page
│   ├── dashboard.html       # User control panel
│   ├── add_recipe.html      # Recipe creation form
│   ├── edit_recipe.html     # Recipe edit form
│   ├── register.html        # Registration page
│   ├── login.html           # Login page
│   ├── public_profile.html  # Public chef profile
│   └── update_profile.html  # Profile settings
│
└── static/
    ├── css/
    │   └── style.css        # Custom Grill & White theme (~43 KB)
    ├── js/
    │   └── main.js          # Modals, validation, scroll effects
    └── images/              # Food photography and backgrounds
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/flavourshare.git
   cd flavourshare
   ```

2. **Create and activate a virtual environment**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**

   ```bash
   python app.py
   ```

5. **Open in your browser**
   ```
   http://127.0.0.1:5000
   ```

> The database file (`flavourshare.db`) is created automatically on first run via `db.create_all()`. No manual database setup is required.

---

## Usage

| Action              | How                                                            |
| ------------------- | -------------------------------------------------------------- |
| Register            | Click **Join Free** in the navbar                              |
| Add a recipe        | Click **Add Recipe** → fill in all fields → **Publish Recipe** |
| Browse recipes      | Click **Explore** → use filters and search                     |
| Edit a recipe       | Dashboard → pencil icon next to a recipe                       |
| Delete a recipe     | Dashboard → trash icon → confirm                               |
| Add a skill         | Dashboard → **+ Add Skill** modal                              |
| Add equipment       | Dashboard → **+ Add Equipment** modal                          |
| View public profile | Click a chef's name on any recipe card                         |

---

## Screenshots

> _(Add screenshots here)_

| Page          | Preview        |
| ------------- | -------------- |
| Homepage      | _(screenshot)_ |
| Explore       | _(screenshot)_ |
| Recipe Detail | _(screenshot)_ |
| Dashboard     | _(screenshot)_ |
| Mobile        | _(screenshot)_ |

---

## Live Demo

🌐 **[https://yourusername.pythonanywhere.com](https://yourusername.pythonanywhere.com)**

> Replace with your actual PythonAnywhere URL after deployment.

---

## Database

Four SQLite tables managed via Flask-SQLAlchemy:

- **users** — accounts, hashed passwords, bio
- **recipes** — title, ingredients, instructions, category, difficulty, image
- **skills** — cooking skill name and proficiency level per user
- **technologies** — kitchen equipment with emoji icon per user

All child tables cascade-delete when a user is removed.

---

## Author

**Your Name** — Your Course Code — Your College

---

_Built with Flask 3.0 · SQLite · Flask-SQLAlchemy 3.1 · Werkzeug 3.0_
