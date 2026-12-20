# ExpiryAlert --- Medicine & Grocery Tracker

ExpiryAlert is an application for managing medicines and groceries,
tracking expiry dates, and identifying products that are expired or
approaching expiry. The project features a Frutiger Aero-inspired
aesthetic, with a clean interface and a fresh, vibrant visual style.

The project includes two implementations:

-   HTML Version: A standalone browser-based application built with
    HTML, CSS, and JavaScript.
-   Python Version: A Flask web application built with Python and
    SQLite, featuring user authentication and individual inventories.

## Features

-   Add, edit, and delete products.
-   Organize medicines and groceries.
-   Track product quantities and expiry dates.
-   View expired and upcoming expiry alerts.
-   View dashboard statistics and inventory analytics.
-   Search and filter products.
-   Maintain activity history.

## Additional Features

The HTML version uses browser local storage to save inventory data and
supports JSON import and export for backups. The Python version includes
user registration and login, separate inventories for individual
accounts, and persistent data storage using an SQLite database.

## Getting Started

### HTML Version

Requirements: A modern web browser.

1.  Clone or download the repository.
2.  Open the `html-version` folder.
3.  Open `ExpiryAlert.html` in your browser.

No installation is required.

### Python Version

Requirements: Python 3.9 or newer and pip.

Clone the repository and navigate to the Python project folder:

``` bash
git clone https://github.com/AreweZerious/ExpiryAlert.git
cd ExpiryAlert/python-version
```

Create a virtual environment:

``` bash
python -m venv .venv
```

Activate the environment.

Windows:

``` bash
.venv\Scripts\activate
```

macOS or Linux:

``` bash
source .venv/bin/activate
```

Install the dependencies:

``` bash
pip install -r requirements.txt
```

Start the application:

``` bash
python app.py
```

When the server is running, open the following address in your browser:

`http://127.0.0.1:5000`

Register an account and log in to start managing your inventory. The
SQLite database is initialized automatically.

## Repository Structure

``` text
ExpiryAlert/
├── README.md
├── html-version/
│   └── ExpiryAlert.html
└── python-version/
    ├── app.py
    ├── requirements.txt
    ├── templates/
    │   ├── base.html
    │   ├── auth.html
    │   ├── dashboard.html
    │   ├── inventory.html
    │   ├── product_form.html
    │   ├── alerts.html
    │   ├── analytics.html
    │   ├── history.html
    │   └── settings.html
    └── static/
        ├── style.css
        └── app.js
```

## Technologies Used

The HTML version is built with HTML5, CSS3, and JavaScript, using
browser local storage for data persistence. The Python version uses
Python, Flask, and SQLite, with HTML, CSS, and JavaScript for its web
interface.

## Notes

-   Data in the HTML version is stored in the browser's local storage.
-   Data in the Python version is stored in an SQLite database.
-   Do not upload personal database files, secret keys, or virtual
    environments to GitHub.

------------------------------------------------------------------------

Developed as an ICT project to demonstrate practical application
development and database management.
