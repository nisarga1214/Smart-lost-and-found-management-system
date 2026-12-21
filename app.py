from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

# CREATE FLASK APPLICATION
app = Flask(__name__)
app.secret_key = "findora_project_secret"

# DATABASE PATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


# DATABASE CONNECTIVITY
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLE AUTOMATICALLY
def create_table():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            item_name TEXT NOT NULL,

            category TEXT NOT NULL,

            item_type TEXT NOT NULL,

            location TEXT NOT NULL,

            description TEXT,

            contact TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    conn.commit()
    conn.close()

    print("Items Table Created Successfully!")


# HOME PAGE
@app.route('/')
def home():

    conn = get_db_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    lost = conn.execute(
        "SELECT COUNT(*) FROM items WHERE item_type='Lost'"
    ).fetchone()[0]

    found = conn.execute(
        "SELECT COUNT(*) FROM items WHERE item_type='Found'"
    ).fetchone()[0]

    recent = conn.execute(
        "SELECT * FROM items ORDER BY id DESC LIMIT 4"
    ).fetchall()

    conn.close()

    return render_template(
        'index.html',
        total=total,
        lost=lost,
        found=found,
        recent=recent
    )


# ADD ITEM
@app.route('/add', methods=['GET', 'POST'])
def add_item():

    if request.method == 'POST':

        item_name = request.form.get('item_name', '').strip()
        category = request.form.get('category', '').strip()
        item_type = request.form.get('item_type', '').strip()
        location = request.form.get('location', '').strip()
        description = request.form.get('description', '').strip()
        contact = request.form.get('contact', '').strip()

        if not all([item_name, category, item_type, location, contact]):
            flash("Please fill all required fields!")
            return redirect(url_for('add_item'))

        if item_type not in ['Lost', 'Found']:
            flash("Invalid item type!")
            return redirect(url_for('add_item'))

        if not (contact.isdigit() and len(contact) == 10):
            flash("Enter a valid 10 digit contact number!")
            return redirect(url_for('add_item'))

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO items
            (item_name, category, item_type, location,
             description, contact)

            VALUES (?, ?, ?, ?, ?, ?)

        """, (
            item_name,
            category,
            item_type,
            location,
            description,
            contact
        ))

        conn.commit()
        conn.close()

        flash("Item Added Successfully!")

        return redirect(url_for('items'))

    return render_template('add_item.html')


# VIEW AND SEARCH ITEMS
@app.route('/items')
def items():

    search = request.args.get('search', '').strip()
    item_type = request.args.get('type', '').strip()

    conn = get_db_connection()

    query = "SELECT * FROM items WHERE 1=1"

    params = []

    if search:

        query += """
            AND (
                item_name LIKE ?
                OR location LIKE ?
                OR category LIKE ?
            )
        """

        value = "%" + search + "%"

        params.extend([value, value, value])

    if item_type in ['Lost', 'Found']:

        query += " AND item_type = ?"

        params.append(item_type)

    query += " ORDER BY id DESC"

    all_items = conn.execute(
        query, params
    ).fetchall()

    conn.close()

    return render_template(
        'items.html',
        items=all_items,
        search=search,
        selected_type=item_type
    )


# DELETE ITEM
@app.route('/delete/<int:item_id>', methods=['POST'])
def delete_item(item_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM items WHERE id = ?",
        (item_id,)
    )

    conn.commit()
    conn.close()

    flash("Item Deleted Successfully!")

    return redirect(url_for('items'))


# RUN APPLICATION
if __name__ == '__main__':

    create_table()

    print("-----------------------------------")
    print("       FINDORA PROJECT")
    print("-----------------------------------")
    print("Database Connected Successfully!")
    print("Table Created Successfully!")
    print("Server Starting...")
    print("-----------------------------------")

    app.run(debug=True)
