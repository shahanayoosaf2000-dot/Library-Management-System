import sqlite3
from datetime import datetime, timedelta

def connect():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # ------------------ BOOK TABLE ------------------ #
    cur.execute("""
        CREATE TABLE IF NOT EXISTS book (
            id INTEGER PRIMARY KEY,
            title TEXT,
            author TEXT,
            category TEXT,
            year INTEGER,
            isbn TEXT,
            quantity INTEGER,
            image_path TEXT,
            book_type TEXT CHECK(book_type IN ('lend', 'sale', 'both')) NOT NULL
        )
    """)
   


    # ------------------ MEMBER TABLE ------------------ #
    cur.execute("""
        CREATE TABLE IF NOT EXISTS member (
            member_id INTEGER PRIMARY KEY,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    """)

   

    cur.execute("""
        CREATE TABLE IF NOT EXISTS borrowed (
            borrow_id INTEGER PRIMARY KEY,
            book_id INTEGER,
            member_id INTEGER,
            borrow_date TEXT,
            return_date TEXT,
            FOREIGN KEY(book_id) REFERENCES book(id),
            FOREIGN KEY(member_id) REFERENCES member(member_id)
        )
    """)



    conn.commit()
    conn.close()


# ------------------ BOOK OPERATIONS ------------------ #
def insert_book(title, author, category, year, isbn, quantity, image_path, book_type):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO book VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?)",
                (title, author, category, year, isbn, quantity, image_path, book_type))
    conn.commit()
    conn.close()

def view_books():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM book")
    rows = cur.fetchall()
    conn.close()
    return rows


def view_books_by_type(book_type):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM book WHERE book_type=?", (book_type,))
    rows = cur.fetchall()
    conn.close()
    return rows


def search_books_by_title(title):
    import sqlite3
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM book WHERE title LIKE ?", ('%' + title + '%',))
    rows = cur.fetchall()
    conn.close()
    return rows

def can_sell(book_id):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT book_type FROM book WHERE id=?", (book_id,))
    result = cur.fetchone()
    conn.close()
    return result and result[0] in ("sale", "both")



def view_lending_books():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM book WHERE book_type='lend' OR book_type='both'")
    rows = cur.fetchall()
    conn.close()
    return rows


def view_sale_books():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # books that are for sale or both
    cur.execute("SELECT * FROM book WHERE book_type IN ('sale', 'both')")
    rows = cur.fetchall()

    conn.close()
    return rows


def view_both_books():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM book WHERE book_type='both'")
    rows = cur.fetchall()
    conn.close()
    return rows


def update_book(book_id, title, author, category, year, isbn, quantity, image_path):
    import sqlite3
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("""
        UPDATE book 
        SET title=?, author=?, category=?, year=?, isbn=?, quantity=?, image_path=?
        WHERE id=?
    """, (title, author, category, year, isbn, quantity, image_path, book_id))
    conn.commit()
    conn.close()


def delete_book(id):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM book WHERE id=?", (id,))
    conn.commit()
    conn.close()



def most_popular_categories():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    cur.execute("""
        SELECT category, COUNT(*) AS times_issued
        FROM borrowed
        JOIN book ON borrowed.book_id = book.id
        GROUP BY category
        ORDER BY times_issued DESC
    """)
    
    data = cur.fetchall()
    conn.close()
    return data


def get_popular_categories():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    cur.execute("""
        SELECT bk.category, COUNT(b.borrow_id) AS borrow_count
        FROM borrowed b
        JOIN book bk ON b.book_id = bk.id
        GROUP BY bk.category
        ORDER BY borrow_count DESC
    """)

    data = cur.fetchall()
    conn.close()
    return data




def borrow_book(book_id, member_id, borrow_date):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # Check book quantity
    cur.execute("SELECT quantity FROM book WHERE id=?", (book_id,))
    result = cur.fetchone()
    if not result or result[0] <= 0:
        conn.close()
        return result and result[0] in ("lend", "both")

    # Decrease book quantity
    cur.execute("UPDATE book SET quantity = quantity - 1 WHERE id=?", (book_id,))

    # Calculate due date (30 days later)
    borrow_dt = datetime.strptime(borrow_date, "%Y-%m-%d").date()
    due_date = borrow_dt + timedelta(days=30)

    # Insert borrow record
    cur.execute("""
        INSERT INTO borrowed (book_id, member_id, borrow_date, return_date)
        VALUES (?, ?, ?, NULL)
    """, (book_id, member_id, borrow_date))

    conn.commit()
    conn.close()
    return True


def return_book(borrow_id, return_date):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # Get borrow info
    cur.execute("""
        SELECT b.book_id, b.borrow_date, bk.quantity
        FROM borrowed b
        JOIN book bk ON b.book_id = bk.id
        WHERE b.borrow_id = ? AND b.return_date IS NULL
    """, (borrow_id,))
    record = cur.fetchone()

    if not record:
        conn.close()
        return False

    book_id, borrow_date, quantity = record
    borrow_dt = datetime.strptime(borrow_date, "%Y-%m-%d").date()
    return_dt = datetime.strptime(return_date, "%Y-%m-%d").date()

    # ❌ Same-day return not allowed
    if return_dt == borrow_dt:
        print("DEBUG: Same day detected")
        conn.close()
        return "same_day"

    # Determine status
    days_diff = (return_dt - borrow_dt).days
    if days_diff > 30:
        status = "⚠️ Overdue"
    else:
        status = "✅ Returned"

    # Update borrowed table
    cur.execute("""
        UPDATE borrowed
        SET return_date = ?, status = ?
        WHERE borrow_id = ?
    """, (return_date, status, borrow_id))

    # Increase book quantity by 1
    cur.execute("UPDATE book SET quantity = quantity + 1 WHERE id = ?", (book_id,))

    conn.commit()
    conn.close()
    return status


def view_borrowed():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT b.borrow_id, bk.title, m.name, m.phone, m.email,
               b.borrow_date,
               DATE(b.borrow_date, '+30 day') AS due_date,
               CASE
                   WHEN b.return_date IS NULL AND DATE('now') > DATE(b.borrow_date, '+30 day') THEN '⚠️ Late'
                   WHEN b.return_date IS NOT NULL THEN '✅ Returned'
                   ELSE '📖 Borrowed'
               END AS status
        FROM borrowed b
        JOIN book bk ON b.book_id = bk.id
        JOIN member m ON b.member_id = m.member_id
    """)
    rows = cur.fetchall()
    conn.close()
    return rows



# ------------------ MEMBER OPERATIONS ------------------ #
def insert_member(name, phone, email):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO member VALUES (NULL, ?, ?, ?)", (name, phone, email))
    conn.commit()
    conn.close()

def view_members():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM member")
    rows = cur.fetchall()
    conn.close()
    return rows

def update_member(member_id, name, phone, email):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("""
        UPDATE member SET
            name = ?,
            phone = ?,
            email = ?
        WHERE member_id = ?
    """, (name, phone, email, member_id))
    conn.commit()
    conn.close()



def delete_member(member_id):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM member WHERE member_id=?", (member_id,))
    conn.commit()
    conn.close()

# ------------------ TRANSACTION OPERATIONS ------------------ #
def issue_book(member_id, book_id, issue_date):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # Add transaction record
    cur.execute("""
        INSERT INTO transactions (member_id, book_id, issue_date, status)
        VALUES (?, ?, ?, ?)
    """, (member_id, book_id, issue_date, "Issued"))

    # Reduce book quantity
    cur.execute("UPDATE book SET quantity = quantity - 1 WHERE id=?", (book_id,))
    conn.commit()
    conn.close()

def return_borrowed_book(trans_id, return_date):
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # Update transaction record
    cur.execute("""
        UPDATE transactions 
        SET return_date=?, status='Returned'
        WHERE trans_id=?
    """, (return_date, trans_id))

    # Increase quantity back
    cur.execute("""
        UPDATE book
        SET quantity = quantity + 1
        WHERE id = (SELECT book_id FROM transactions WHERE trans_id=?)
    """, (trans_id,))

    conn.commit()
    conn.close()

def view_transactions():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT t.trans_id, m.name, b.title, t.issue_date, t.return_date, t.status
        FROM transactions t
        JOIN member m ON t.member_id = m.member_id
        JOIN book b ON t.book_id = b.id
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


#..................analysis........................#

def get_library_stats():
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    stats = {}

    # Total books
    cur.execute("SELECT COUNT(*) FROM book")
    stats["total_books"] = cur.fetchone()[0]

    # Books by type
    cur.execute("SELECT COUNT(*) FROM book WHERE book_type = 'sale'")
    stats["books_for_sale"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM book WHERE book_type = 'lend'")
    stats["books_for_lend"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM book WHERE book_type = 'both'")
    stats["books_for_both"] = cur.fetchone()[0]

    # Borrowed books
    cur.execute("SELECT COUNT(*) FROM borrowed WHERE return_date IS NULL")
    stats["borrowed_books"] = cur.fetchone()[0]

    # Overdue books
    cur.execute("""
        SELECT COUNT(*) 
        FROM borrowed 
        WHERE return_date IS NULL 
        AND date(borrow_date, '+30 days') < date('now')
    """)
    stats["overdue_books"] = cur.fetchone()[0]

    conn.close()
    return stats



# Initialize database on first import
connect()