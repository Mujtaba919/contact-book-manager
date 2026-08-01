# Contact Book Manager

A desktop contact management application built with Python and Tkinter, using MS Access as the backend database via `pyodbc`. Designed with a clean, custom dark theme UI for a smoother user experience than the default Tkinter look.

## Features

- **Full CRUD operations** — Create, Read, Update, and Delete contacts
- **Live search** — filter contacts instantly as you type, matching against name, email, or phone number
- **Persistent storage** — all data is stored in an MS Access database (`ContactBook.accdb`) via `pyodbc`
- **Custom dark theme** — a polished, easy-on-the-eyes interface built on top of Tkinter
- **Data fields** — Name, Email, Phone, Note, and Address per contact

## Tech Stack

- **Language:** Python
- **GUI:** Tkinter
- **Database:** Microsoft Access (`.accdb`)
- **Database connector:** pyodbc

## How to Run

### Prerequisites
- Python 3.x installed
- Microsoft Access Database Engine (required for `pyodbc` to connect to `.accdb` files) — [download here](https://www.microsoft.com/en-us/download/details.aspx?id=54920) if not already installed
- Install the required Python package:
```bash
  pip install pyodbc
```

### Steps
1. Clone this repository:
```bash
   git clone https://github.com/Mujtaba919/contact-book-manager.git
```
2. Navigate into the project folder:
```bash
   cd contact-book-manager
```
3. Make sure `ContactBook.accdb` is in the same folder as `ContactBookManager.py`
4. Run the application:
```bash
   python ContactBookManager.py
```

## Project Structure