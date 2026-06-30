from pathlib import Path
import sqlite3
from contextlib import closing

from flask import Flask, flash, redirect, render_template, request, url_for


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "contacts.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "contact-book-development-key"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    with closing(get_db()) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT DEFAULT '',
                address TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def contact_form_data():
    return {
        "name": request.form.get("name", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "email": request.form.get("email", "").strip(),
        "address": request.form.get("address", "").strip(),
        "notes": request.form.get("notes", "").strip(),
    }


def validate_contact(contact):
    if not contact["name"]:
        return "Name is required."
    if not contact["phone"]:
        return "Phone number is required."
    if len(contact["name"]) > 80:
        return "Name must be 80 characters or fewer."
    if len(contact["phone"]) > 30:
        return "Phone number must be 30 characters or fewer."
    if contact["email"] and ("@" not in contact["email"] or len(contact["email"]) > 120):
        return "Enter a valid email address."
    return None


def find_contact(contact_id):
    with closing(get_db()) as connection:
        return connection.execute(
            "SELECT * FROM contacts WHERE id = ?", (contact_id,)
        ).fetchone()


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    with closing(get_db()) as connection:
        if query:
            pattern = f"%{query}%"
            contacts = connection.execute(
                """
                SELECT * FROM contacts
                WHERE name LIKE ? OR phone LIKE ? OR email LIKE ? OR address LIKE ?
                ORDER BY name COLLATE NOCASE
                """,
                (pattern, pattern, pattern, pattern),
            ).fetchall()
        else:
            contacts = connection.execute(
                "SELECT * FROM contacts ORDER BY name COLLATE NOCASE"
            ).fetchall()

    return render_template("index.html", contacts=contacts, query=query)


@app.route("/contact/add", methods=["GET", "POST"])
def add_contact():
    contact = contact_form_data() if request.method == "POST" else {}
    if request.method == "POST":
        error = validate_contact(contact)
        if error:
            flash(error, "error")
        else:
            with closing(get_db()) as connection:
                connection.execute(
                    """
                    INSERT INTO contacts (name, phone, email, address, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    tuple(contact.values()),
                )
                connection.commit()
            flash(f"{contact['name']} was added.", "success")
            return redirect(url_for("index"))

    return render_template("form.html", contact=contact, mode="add")


@app.route("/contact/<int:contact_id>")
def view_contact(contact_id):
    contact = find_contact(contact_id)
    if contact is None:
        flash("Contact not found.", "error")
        return redirect(url_for("index"))
    return render_template("detail.html", contact=contact)


@app.route("/contact/<int:contact_id>/edit", methods=["GET", "POST"])
def edit_contact(contact_id):
    existing = find_contact(contact_id)
    if existing is None:
        flash("Contact not found.", "error")
        return redirect(url_for("index"))

    contact = contact_form_data() if request.method == "POST" else dict(existing)
    if request.method == "POST":
        error = validate_contact(contact)
        if error:
            flash(error, "error")
        else:
            with closing(get_db()) as connection:
                connection.execute(
                    """
                    UPDATE contacts
                    SET name = ?, phone = ?, email = ?, address = ?, notes = ?
                    WHERE id = ?
                    """,
                    (*contact.values(), contact_id),
                )
                connection.commit()
            flash(f"{contact['name']} was updated.", "success")
            return redirect(url_for("view_contact", contact_id=contact_id))

    return render_template("form.html", contact=contact, mode="edit")


@app.route("/contact/<int:contact_id>/delete", methods=["POST"])
def delete_contact(contact_id):
    contact = find_contact(contact_id)
    if contact is None:
        flash("Contact not found.", "error")
    else:
        with closing(get_db()) as connection:
            connection.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
            connection.commit()
        flash(f"{contact['name']} was deleted.", "success")
    return redirect(url_for("index"))


create_table()

if __name__ == "__main__":
    app.run(debug=True)
