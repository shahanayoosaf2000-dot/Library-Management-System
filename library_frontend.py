from tkinter import *
from tkinter import ttk, messagebox, filedialog
from datetime import date
from PIL import Image, ImageTk
import library_backend
from datetime import datetime, timedelta


# ---------------- WINDOW SETUP ---------------- #
window = Tk()
window.title("Library Shop Management System")
window.geometry("1000x650")
window.config(bg="#f5f5f5")

style = ttk.Style()
style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))
style.configure("Treeview", font=("Helvetica", 10), rowheight=25)
style.theme_use("clam")

#-------------------refresh.......................#

def refresh_all():
    try:
        # clear all input fields
        for widget in tab_books.winfo_children():
            if isinstance(widget, ttk.Entry) or isinstance(widget, Entry):
                widget.delete(0, END)

        for widget in tab_members.winfo_children():
            if isinstance(widget, ttk.Entry) or isinstance(widget, Entry):
                widget.delete(0, END)

        for widget in tab_borrowed.winfo_children():
            if isinstance(widget, ttk.Entry) or isinstance(widget, Entry):
                widget.delete(0, END)
        
        # clear displayed book cover image
        image_label.config(image="", text="")
        image_label.image = None

        # refresh Treeviews or Lists
        view_books()
        view_members()
        view_borrowed_command()

        messagebox.showinfo("Refreshed", "All pages reloaded successfully!")

    except Exception as e:
        messagebox.showerror("Error", f"Refresh failed:\n{e}")


# Notebook Tabs
tabs = ttk.Notebook(window)
tab_books = Frame(tabs, bg="#fafafa")
tab_members = Frame(tabs, bg="#fafafa")
tab_borrowed = Frame(tabs,bg="#fafafa")
tab_transactions = Frame(tabs, bg="#fafafa")
tab_analysis = Frame(tabs, bg="#fafafa")

tabs.add(tab_books, text="Books")
tabs.add(tab_members, text="Members")
tabs.add(tab_borrowed, text='Borrowed Books')
tabs.add(tab_analysis, text="Analysis")
tabs.pack(expand=1, fill="both")


# -----------------------------------------------------------
# BOOKS TAB
# -----------------------------------------------------------

def view_books():
    book_list.delete(*book_list.get_children())
    for row in library_backend.view_books():
        book_list.insert("", END, values=row)

def update_tree(rows):
    for item in book_list.get_children():
        book_list.delete(item)
    for row in rows:
        book_list.insert("", END, values=row)


def show_lend_books():
    records = library_backend.view_lending_books()
    update_tree(records)

def show_sale_books():
    records = library_backend.view_sale_books()
    update_tree(records)

def show_both_books():
    records = library_backend.view_both_books()
    update_tree(records)

def browse_image():
    file_path = filedialog.askopenfilename(
        title="Select Book Cover",
        filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif")]
    )
    image_path.set(file_path)
    if file_path:
        img = Image.open(file_path)
        img = img.resize((100, 120))
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img



def add_book():
    if not title_text.get() or not author_text.get():
        messagebox.showwarning("Missing Data", "Please fill all fields before adding a book.")
        return

    library_backend.insert_book(
        title_text.get(),
        author_text.get(),
        category_text.get(),
        year_text.get(),
        isbn_text.get(),
        qty_text.get(),
        image_path.get(),
        book_type_var.get()
    )

    # Refresh the table
    view_books()

    # Clear all text fields
    title_text.set("")
    author_text.set("")
    category_text.set("")
    year_text.set("")
    isbn_text.set("")
    qty_text.set("")
    image_path.set("")

    # Remove preview image
    image_label.config(image="", text="")

    messagebox.showinfo("Success", "Book added successfully!")

def delete_book():
    selected = book_list.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a book first.")
        return
    item = book_list.item(selected[0])
    book_id = item["values"][0]
    library_backend.delete_book(book_id)
    view_books()
    messagebox.showinfo("Deleted", "Book deleted successfully!")

def update_book():
    selected = book_list.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a book to update.")
        return

    item = book_list.item(selected[0])
    book_id = item["values"][0]

    if not title_text.get() or not author_text.get():
        messagebox.showwarning("Missing Data", "Please fill all fields before updating.")
        return

    # Update record in the database
    library_backend.update_book(
        book_id,
        title_text.get(),
        author_text.get(),
        category_text.get(),
        year_text.get(),
        isbn_text.get(),
        qty_text.get(),
        image_path.get()
    )

    view_books()

 #  Clear all text fields
    title_text.set("")
    author_text.set("")
    category_text.set("")
    year_text.set("")
    isbn_text.set("")
    qty_text.set("")
    image_path.set("")
    book_type_var.set("")

    # Remove preview image
    image_label.config(image="", text="")
    image_label.image = None

    messagebox.showinfo("Updated", "Book details updated successfully!")





def view_cover():
    selected = book_list.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a book first.")
        return
    item = book_list.item(selected[0])
    book_id = item["values"][0]
    import sqlite3
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()
    cur.execute("SELECT image_path FROM book WHERE id=?", (book_id,))
    row = cur.fetchone()
    conn.close()
    if row and row[0]:
        top = Toplevel(window)
        top.title("Book Cover")
        img = Image.open(row[0])
        img = img.resize((250, 300))
        img = ImageTk.PhotoImage(img)
        Label(top, image=img).pack(padx=20, pady=20)
        top.image = img
    else:
        messagebox.showinfo("No Image", "No cover image found for this book.")



# --- Labels and Entries ---
Label(tab_books, text="Title", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky=W)
Label(tab_books, text="Author", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=10, pady=5, sticky=W)
Label(tab_books, text="Year", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky=W)
Label(tab_books, text="ISBN", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=1, column=2, padx=10, pady=5, sticky=W)
Label(tab_books, text="Category", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=2, column=0, padx=10, pady=5, sticky=W)
Label(tab_books, text="Quantity", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=2, column=2, padx=10, pady=5, sticky=W)

title_text = StringVar(); Entry(tab_books, textvariable=title_text, width=30).grid(row=0, column=1)
author_text = StringVar(); Entry(tab_books, textvariable=author_text, width=30).grid(row=0, column=3)
year_text = StringVar(); Entry(tab_books, textvariable=year_text, width=30).grid(row=1, column=1)
isbn_text = StringVar(); Entry(tab_books, textvariable=isbn_text, width=30).grid(row=1, column=3)
category_text = StringVar(); Entry(tab_books, textvariable=category_text, width=30).grid(row=2, column=1)
qty_text = StringVar(); Entry(tab_books, textvariable=qty_text, width=30).grid(row=2, column=3)

# --- Image section ---
Label(tab_books, text="Book Image", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=3, column=0, padx=10, pady=5, sticky=W)
image_path = StringVar()
Button(tab_books, text="Browse", command=browse_image, bg="#4a90e2", fg="white", relief="raised").grid(row=3, column=1, pady=5)
image_label = Label(tab_books, bg="#fafafa")
image_label.grid(row=3, column=2, padx=10, pady=5)


# Book Type Label & Dropdown
Label(tab_books, text="Book Type", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=4, padx=10, pady=5, sticky=W)

book_type_var = StringVar()
book_type_dropdown = ttk.Combobox(
    tab_books, textvariable=book_type_var, values=["lend", "sale", "both"], state="readonly", width=28
)
book_type_dropdown.grid(row=1, column=4, padx=10, pady=5, sticky = W)
book_type_dropdown.current(0)


# --- Treeview ---



# --- Add Filter Buttons Next to Search ---
Button(tab_books, text="Show Lending Books", width=18, bg="#3498db", fg="white", command=show_lend_books).grid(row=4, column=5, padx=5)
Button(tab_books, text="Show Sale Books", width=18, bg="#9b59b6", fg="white", command=show_sale_books).grid(row=4, column=6, padx=5)
Button(tab_books, text="Show Both", width=18, bg="#2ecc71", fg="white", command=show_both_books).grid(row=4, column=7, padx=5)




# --- Search Section (Search by Title or ISBN only) ---
def search_books():
    title = search_text.get().strip()
    if not title:
        messagebox.showinfo("Search", "Please enter a book title to search.")
        return

    # Search only by title
    results = library_backend.search_books_by_title(title)

    # Clear old results
    book_list.delete(*book_list.get_children())

    if not results:
        messagebox.showinfo("No Results", f"No books found with title '{title}'.")
        view_books()
        return

    # Insert results
    for row in results:
        book_list.insert("", END, values=row)

    # Highlight and popup for first result
    first_item = book_list.get_children()[0]
    book_list.selection_set(first_item)
    book_list.focus(first_item)
    book_list.see(first_item)
    show_book_popup(results[0])




def clear_search():
    """Stop search and reload all books"""
    search_text.set("")
    view_books()
    messagebox.showinfo("Search Stopped", "All books are now visible again.")


def show_book_popup(book):
    """Popup window with detailed book information"""
    popup = Toplevel(window)
    popup.title("Book Details")
    popup.geometry("420x450")
    popup.config(bg="#fafafa")

    Label(popup, text="Book Information", bg="#fafafa",
          font=("Segoe UI", 14, "bold")).pack(pady=10)

    details = f"""
    Title: {book[1]}
    Author: {book[2]}
    Category: {book[3]}
    Year: {book[4]}
    ISBN: {book[5]}
    Quantity: {book[6]}
    """

    Label(popup, text=details, justify=LEFT, bg="#fafafa",
          font=("Segoe UI", 11)).pack(padx=20, pady=10)

    # Show book image if available
    if book[7]:
        try:
            img = Image.open(book[7])
            img = img.resize((120, 150))
            img = ImageTk.PhotoImage(img)
            img_label = Label(popup, image=img, bg="#fafafa")
            img_label.image = img
            img_label.pack(pady=10)
        except:
            Label(popup, text="(Image not found)", bg="#fafafa", fg="red").pack()

    Button(popup, text="Close", width=12, bg="#2980b9", fg="white",
           command=popup.destroy).pack(pady=15)


# --- Search Bar UI ---
Label(tab_books, text="Search Book by Title:", bg="#fafafa",
      font=("Arial", 10, "bold")).grid(row=3, column=3, padx=10, pady=5, sticky=W)

search_text = StringVar()

# Create an Entry widget and bind Enter key
search_entry = Entry(tab_books, textvariable=search_text, width=30)
search_entry.grid(row=3, column=4, padx=5)

# Pressing Enter triggers search_books()
search_entry.bind("<Return>", lambda event: search_books())

# Buttons
Button(tab_books, text="Search", width=10, bg="#16a085", fg="white",
       command=search_books).grid(row=3, column=5, padx=5)
Button(tab_books, text="Stop Search", width=12, bg="#e67e22", fg="white",
       command=clear_search).grid(row=3, column=6, padx=5)


#................Treeview....................................

cols = ("ID","Title","Author","Category","Year","ISBN","Qty","Image","book_ype")
book_list = ttk.Treeview(tab_books, columns=cols, show="headings", height=12)
for col in cols:
    book_list.heading(col, text=col)
    book_list.column(col, width=100)
book_list.grid(row=4, column=0, columnspan=5, pady=10, sticky="nsew")


def select_book(event):
    selected = book_list.selection()
    if not selected:
        return
    item = book_list.item(selected[0])
    record = item["values"]

    # Fill entry boxes with selected data
    title_text.set(record[1])
    author_text.set(record[2])
    category_text.set(record[3])
    year_text.set(record[4])
    isbn_text.set(record[5])
    qty_text.set(record[6])
    image_path.set(record[7])
    book_type_var.set(record[8])

    # Show preview image (if available)
    if record[7]:
        try:
            img = Image.open(record[7])
            img = img.resize((100, 120))
            img = ImageTk.PhotoImage(img)
            image_label.config(image=img)
            image_label.image = img
        except:
            image_label.config(image="", text="Image not found")
book_list.bind("<Double-1>", select_book)



# --- Buttons ---
# Button(tab_books, text="View All", width=12, bg="#27ae60", fg="white", command=view_books).grid(row=5, column=0, pady=10)
Button(tab_books, text="Refresh", bg="#e6e6e6", command=refresh_all).grid(
    row=5, column=0, padx=10, pady=10, sticky=W
)
Button(tab_books, text="Add Book", width=12, bg="#2980b9", fg="white", command=add_book).grid(row=5, column=1)
Button(tab_books, text="Delete Book", width=12, bg="#c0392b", fg="white", command=delete_book).grid(row=5, column=2)
Button(tab_books, text="View Cover", width=12, bg="#8e44ad", fg="white", command=view_cover).grid(row=5, column=3)
Button(tab_books, text="Update Book", width=12, bg="#f39c12", fg="white", command=update_book).grid(row=5, column=4)


# -----------------------------------------------------------
# MEMBERS TAB
# -----------------------------------------------------------
def view_members():
    member_list.delete(*member_list.get_children())
    for row in library_backend.view_members():
        member_list.insert("", END, values=row)

def add_member():
    if not member_name.get() or not member_phone.get() or not member_email.get():
        messagebox.showwarning("Missing Data", "Please fill all member details before adding.")
        return

    library_backend.insert_member(
        member_name.get(),
        member_phone.get(),
        member_email.get()
    )

    # Refresh table
    view_members()

    #  Clear input boxes
    member_name.set("")
    member_phone.set("")
    member_email.set("")

    messagebox.showinfo("Added", "Member added successfully!")


def delete_member_command():
    selected = member_list.focus()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a member to delete!")
        return

    values = member_list.item(selected, "values")
    member_id = values[0]

    library_backend.delete_member(member_id)
    view_members()
    messagebox.showinfo("Success", "Member deleted successfully!")

def update_member_command():
    selected = member_list.focus()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a member to update!")
        return

    values = member_list.item(selected, "values")
    member_id = values[0]

    if not member_name.get() or not member_phone.get() or not member_email.get():
        messagebox.showwarning("Missing Data", "Please fill all member details before updating.")
        return

    library_backend.update_member(
        member_id,
        member_name.get(),
        member_phone.get(),
        member_email.get()
    )

    view_members()

    member_name.set("")
    member_phone.set("")
    member_email.set("")

    messagebox.showinfo("Updated", "Member updated successfully!")

def select_member(event):
    selected = member_list.focus()
    if not selected:
        return

    values = member_list.item(selected, "values")
    member_name.set(values[1])
    member_phone.set(values[2])
    member_email.set(values[3])






Label(tab_members, text="Name", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5)
Label(tab_members, text="Phone", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=10, pady=5)
Label(tab_members, text="Email", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=5)

member_name = StringVar(); Entry(tab_members, textvariable=member_name, width=30).grid(row=0, column=1)
member_phone = StringVar(); Entry(tab_members, textvariable=member_phone, width=30).grid(row=0, column=3)
member_email = StringVar(); Entry(tab_members, textvariable=member_email, width=30).grid(row=1, column=1)

member_list = ttk.Treeview(tab_members, columns=("ID","Name","Phone","Email"), show="headings", height=12)
for col in ("ID","Name","Phone","Email"):
    member_list.heading(col, text=col)
member_list.grid(row=2, column=0, columnspan=4, pady=10)

Button(tab_members, text="Refresh", bg="#e6e6e6", command=refresh_all).grid(
    row=3, column=0, padx=10, pady=10, sticky=W
)


# Button(tab_members, text="View Members", width=15, bg="#27ae60", fg="white", command=view_members).grid(row=3, column=0, pady=5)
Button(tab_members, text="Add Member", width=15, bg="#2980b9", fg="white", command=add_member).grid(row=3, column=1, pady=5)

Button(tab_members, text="Update Member", width=15, bg="#f39c12", fg="white", command=update_member_command).grid(row=3, column=2, pady=5)
member_list.bind("<Double-1>", select_member)

Button(tab_members, text="Delete Member", bg="#ff6961", command=delete_member_command).grid(
    row=3, column=3, padx=10, pady=10
)


# -----------------------------------------------------------
# BORROWED BOOKS TAB
# -----------------------------------------------------------


# --- Borrow Section ---

Label(tab_borrowed, text="Book ID", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky=W)
borrow_book_id = StringVar()
Entry(tab_borrowed, textvariable=borrow_book_id, width=25).grid(row=0, column=1, padx=5)

Label(tab_borrowed, text="Member ID", bg="#fafafa", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky=W)
borrow_member_id = StringVar()
Entry(tab_borrowed, textvariable=borrow_member_id, width=25).grid(row=1, column=1, padx=5)


# --- Borrow / Return / View Functions ---

def borrow_command():
    """Borrow a book for 30 days"""
    success = library_backend.borrow_book(
        borrow_book_id.get(),
        borrow_member_id.get(),
        str(date.today())
    )
    if success:
        messagebox.showinfo("Success", "Book borrowed successfully! Due in 30 days.")
        view_borrowed_command()
    else:
        messagebox.showerror("Unavailable", "Book not available or invalid IDs.")

    borrow_book_id.set("")
    borrow_member_id.set("")


def return_command():
    """Return a borrowed book"""
    selected = borrow_list.focus()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a borrowed record first.")
        return

    values = borrow_list.item(selected, 'values')
    borrow_id = values[0]
    return_date = date.today().strftime("%Y-%m-%d")

    status = library_backend.return_book(borrow_id, return_date)
    

    if status == "same_day":
        messagebox.showerror("Not Allowed", "Cannot return the book on the same day it was borrowed!")
    elif status == "⚠️ Overdue":
        messagebox.showwarning("Overdue Return", "Book returned after due date. Marked as overdue.")
    elif status == "✅ Returned":
        messagebox.showinfo("Returned", "Book returned successfully!")
    else:
        messagebox.showerror("Error", "Failed to process return. Please try again.")

   


def view_borrowed_command():
    """Show all borrowed books and warn for late returns"""
    borrow_list.delete(*borrow_list.get_children())

    late_count = 0
    for row in library_backend.view_borrowed():
        borrow_list.insert("", "end", values=row)
        if row[-1] == "⚠️ Late":
            late_count += 1

    if late_count > 0:
        messagebox.showwarning("Late Return Alert", f"{late_count} member(s) are late returning books!")


# --- Buttons ---

Button(tab_borrowed, text="Borrow", width=12, bg="#2980b9", fg="white",
       command=borrow_command).grid(row=2, column=0, pady=10, padx=5)

Button(tab_borrowed, text="Return", width=12, bg="#27ae60", fg="white",
       command=return_command).grid(row=2, column=1, pady=10, padx=5)

Button(tab_borrowed, text="View All", width=12, bg="#8e44ad", fg="white",
       command=view_borrowed_command).grid(row=2, column=2, pady=10, padx=5)

Button(tab_borrowed, text="Refresh", bg="#e6e6e6", command=refresh_all).grid(
    row=10, column=0, padx=10, pady=10, sticky=W
)


# --- Treeview for Borrowed Books ---

cols = ("Borrow ID", "Book Title", "Member Name", "Phone", "Email", "Borrow Date", "Due Date", "Status")
borrow_list = ttk.Treeview(tab_borrowed, columns=cols, show="headings", height=12)

for col in cols:
    borrow_list.heading(col, text=col)
    borrow_list.column(col, width=120)

borrow_list.grid(row=3, column=0, columnspan=4, pady=10, padx=10, sticky="nsew")




# -----------------------------------------------------------
# TRANSACTIONS TAB
# -----------------------------------------------------------




# -----------------------------------------------------------
# ANALYSIS TAB
# -----------------------------------------------------------


def view_popular_categories():
    data = library_backend.most_popular_categories()

    # Clear previous entries
    analysis_list.delete(*analysis_list.get_children())
    
    # Insert all categories into table
    for row in data:
        analysis_list.insert("", "end", values=row)


# ------------------ Summary Table --------------------- #

def view_summary():
    data = library_backend.get_library_stats()
    
    # Clear summary table
    summary_table.delete(*summary_table.get_children())
    
    # Insert formatted data
    summary_table.insert("", "end", values=("Total Books", data["total_books"]))
    summary_table.insert("", "end", values=("Books for Sale", data["books_for_sale"]))
    summary_table.insert("", "end", values=("Books for Lend", data["books_for_lend"]))
    summary_table.insert("", "end", values=("Books for Both", data["books_for_both"]))
    summary_table.insert("", "end", values=("Borrowed Books", data["borrowed_books"]))
    summary_table.insert("", "end", values=("Overdue Books", data["overdue_books"]))


# Create Treeview for summary
summary_table = ttk.Treeview(tab_analysis, columns=("Metric", "Count"), show="headings", height=6)
summary_table.heading("Metric", text="Metric")
summary_table.heading("Count", text="Count")
summary_table.column("Metric", width=150, anchor=W)
summary_table.column("Count", width=100, anchor=CENTER)
summary_table.pack(padx=20, pady=10)

Button(tab_analysis, text="Show Summary",
       command=view_summary, bg="#9b59b6", fg="white").pack(pady=5)


def refresh_current_page():
    page = tabs.tab(tabs.select(), "text")  
    if "Books" in page:
        view_books()
    elif "Members" in page:
        view_members()
    elif "Borrowed" in page:
        view_borrowed_command()
    elif "Analysis" in page:
        view_popular_categories()
        view_summary()



analysis_list = ttk.Treeview(tab_analysis, 
                             columns=("Category", "Times Issued"), 
                             show="headings", height=12)
analysis_list.heading("Category", text="Category")
analysis_list.heading("Times Issued", text="Times Issued")

# Set fixed column widths
analysis_list.column("Category", width=150, anchor="w")
analysis_list.column("Times Issued", width=200, anchor="center")

analysis_list.pack(padx=20, pady=10)


Button(tab_analysis, text="Show Results", 
       command=view_popular_categories, 
       bg="#4a90e2", fg="white").pack(pady=10)




def show_category_barchart():
    import matplotlib.pyplot as plt
    from tkinter import filedialog
    from tkinter import messagebox

    data = library_backend.most_popular_categories()

    if not data:
        messagebox.showinfo("No Data", "No category borrowing records available.")
        return

    # Keep only the top 5 categories
    top_5_data = data[:5]

    categories = [row[0] for row in top_5_data]
    counts = [row[1] for row in top_5_data]

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.barh(categories, counts)
    ax.set_xlabel("Times Issued")
    ax.set_ylabel("Category")
    ax.set_title("Top 5 Most Popular Book Categories")

    plt.tight_layout()
    
    # Display the chart
    plt.show()

    # Optional: Ask if the user wants to save the chart
    save_image = messagebox.askyesno("Save Chart", "Would you like to save this chart?")
    if save_image:
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Files", "*.png"), ("JPEG Files", "*.jpg"), ("All Files", "*.*")],
            title="Save Chart As..."
        )
        if file_path:
            fig.savefig(file_path)
            messagebox.showinfo("Saved", f"Chart saved successfully at:\n{file_path}")


Button(tab_analysis, text="Show Bar Chart",
       command=show_category_barchart,
       bg="#27ae60", fg="white").pack(pady=5)




#.........................................................

# Function for refresh regardless of tab
def refresh_current_page():
    page = tabs.tab(tabs.select(), "text")  
    if "Books" in page:
        view_books()
    elif "Members" in page:
        view_members()
    elif "Borrowed" in page:
        view_borrowed_command()
    elif "Analysis" in page:
        view_popular_categories()


# Load all data automatically when the app starts
view_books()
view_members()
# view_transactions()
view_borrowed_command()

# Run window
window.mainloop()