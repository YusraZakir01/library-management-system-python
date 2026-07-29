import json
import os
import re
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CURRENT_YEAR = datetime.now().year
FINE_PER_DAY = 1.00

BOOKS_FILE = os.path.join(BASE_DIR, 'books.json')
MEMBERS_FILE = os.path.join(BASE_DIR, 'members.json')
BORROW_RECORDS_FILE = os.path.join(BASE_DIR, 'borrow_records.json')

DEFAULT_BOOKS = [
    {
        "id": 1,
        "title": "To Kill a Mockingbird",
        "author": "Harper Lee",
        "year": 1960,
        "available": True
    },
    {
        "id": 2,
        "title": "1984",
        "author": "George Orwell",
        "year": 1949,
        "available": True
    },
    {
        "id": 3,
        "title": "Pride and Prejudice",
        "author": "Jane Austen",
        "year": 1813,
        "available": True
    }
]

books = []
members = []
borrow_records = []

# ========== HELPERS ==========

def read_int(prompt):
    """Read an integer from the user. Returns None if input is invalid/empty/negative."""
    try:
        val = int(input(prompt))
        if val < 0:
            print("Value cannot be negative.")
            return None
        return val
    except ValueError:
        print("Invalid input. Please enter a valid number.")
        return None


def validate_email(email):
    """Basic email validation: must contain @ and a dot after the @."""
    if '@' not in email:
        return False
    local, _, domain = email.partition('@')
    if not local or not domain:
        return False
    if '.' not in domain:
        return False
    return True


def is_duplicate_email(email, exclude_id=None):
    """Check if email already exists among members, optionally excluding a member ID."""
    for m in members:
        if m['email'].lower() == email.lower() and (exclude_id is None or m['id'] != exclude_id):
            return True
    return False


def validate_year(year):
    """Validate publication year: must be between ~1450 and current year."""
    if year < 1450:
        print(f"Invalid year. The earliest accepted year is 1450 (got {year}).")
        return False
    if year > CURRENT_YEAR:
        print(f"Invalid year. Year cannot be in the future (got {year}, current is {CURRENT_YEAR}).")
        return False
    return True


def get_book_live_title(book_id):
    """Look up a book's current title by its ID. Returns None if book not found."""
    book = find_book(book_id)
    return book['title'] if book else None


def get_member_name(member_id):
    """Look up a member's name by ID."""
    member = find_member(member_id)
    return member['name'] if member else "Unknown"


# ========== SAVE / LOAD ==========

def save_books():
    with open(BOOKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(books, f, indent=4)

def save_members():
    with open(MEMBERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(members, f, indent=4)

def save_borrow_records():
    with open(BORROW_RECORDS_FILE, 'w', encoding='utf-8') as f:
        json.dump(borrow_records, f, indent=4)

def load_books():
    global books
    try:
        with open(BOOKS_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content:
                books = json.loads(content)
            else:
                raise json.JSONDecodeError("Empty file", "", 0)
    except (FileNotFoundError, json.JSONDecodeError):
        books = [b.copy() for b in DEFAULT_BOOKS]
        save_books()

def load_members():
    global members
    try:
        with open(MEMBERS_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content:
                members = json.loads(content)
            else:
                members = []
    except (FileNotFoundError, json.JSONDecodeError):
        members = []
        save_members()

def load_borrow_records():
    global borrow_records
    try:
        with open(BORROW_RECORDS_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content:
                borrow_records = json.loads(content)
            else:
                borrow_records = []
    except (FileNotFoundError, json.JSONDecodeError):
        borrow_records = []
        save_borrow_records()

def find_book(book_id):
    for book in books:
        if book['id'] == book_id:
            return book
    return None

def find_member(member_id):
    for member in members:
        if member['id'] == member_id:
            return member
    return None

def get_next_book_id():
    if not books:
        return 1
    return max(book['id'] for book in books) + 1

def get_next_member_id():
    if not members:
        return 1
    return max(member['id'] for member in members) + 1

def get_next_borrow_record_id():
    if not borrow_records:
        return 1
    return max(r['id'] for r in borrow_records) + 1

# ========== BOOK MANAGEMENT ==========

def add_book():
    print("\n" + "-" * 40)
    print("Add New Book")
    print("-" * 40)
    title = input("Enter book title: ").strip()
    if not title:
        print("Book title cannot be empty.")
        return
    author = input("Enter author name: ").strip()
    if not author:
        print("Author name cannot be empty.")
        return
    year = read_int("Enter publication year: ")
    if year is None:
        return
    if not validate_year(year):
        return

    book = {
        "id": get_next_book_id(),
        "title": title,
        "author": author,
        "year": year,
        "available": True
    }
    books.append(book)
    save_books()
    print(f"Book '{title}' added successfully with ID {book['id']}.")

def list_books():
    print("\n" + "-" * 60)
    print("All Books")
    print("-" * 60)
    if not books:
        print("No books in the library.")
        return
    print(f"{'ID':<5} {'Title':<30} {'Author':<20} {'Year':<6} {'Status':<10}")
    print("-" * 60)
    for book in books:
        status = "Available" if book['available'] else "Borrowed"
        print(f"{book['id']:<5} {book['title'][:29]:<30} {book['author'][:19]:<20} {book['year']:<6} {status:<10}")

def search_books():
    print("\n" + "-" * 40)
    print("Search Books")
    print("-" * 40)
    search_term = input("Enter search term (title or author): ").strip().lower()
    if not search_term:
        print("Search term cannot be empty.")
        return

    results = [b for b in books if search_term in b['title'].lower() or search_term in b['author'].lower()]
    if not results:
        print("No books found matching your search.")
        return

    print(f"\nFound {len(results)} book(s):")
    print(f"{'ID':<5} {'Title':<30} {'Author':<20} {'Year':<6} {'Status':<10}")
    print("-" * 60)
    for book in results:
        status = "Available" if book['available'] else "Borrowed"
        print(f"{book['id']:<5} {book['title'][:29]:<30} {book['author'][:19]:<20} {book['year']:<6} {status:<10}")

def update_book():
    print("\n" + "-" * 40)
    print("Update Book")
    print("-" * 40)
    book_id = read_int("Enter book ID to update: ")
    if book_id is None:
        return

    book = find_book(book_id)
    if not book:
        print(f"Book with ID {book_id} not found.")
        return

    print(f"Current details: {book['title']} by {book['author']} ({book['year']})")
    print("Leave fields blank to keep current value.")

    title = input(f"New title [{book['title']}]: ").strip()
    if title:
        # Warn if book is currently borrowed
        if not book['available']:
            print("Note: This book is currently borrowed. The title will be updated live in all views.")
        book['title'] = title

    author = input(f"New author [{book['author']}]: ").strip()
    if author:
        book['author'] = author

    year_str = input(f"New year [{book['year']}]: ").strip()
    if year_str:
        try:
            new_year = int(year_str)
            if validate_year(new_year):
                book['year'] = new_year
        except ValueError:
            print("Invalid year. Keeping current value.")

    save_books()
    print(f"Book ID {book_id} updated successfully.")

def delete_book():
    print("\n" + "-" * 40)
    print("Delete Book")
    print("-" * 40)
    book_id = read_int("Enter book ID to delete: ")
    if book_id is None:
        return

    book = find_book(book_id)
    if not book:
        print(f"Book with ID {book_id} not found.")
        return

    if not book['available']:
        print(f"Cannot delete '{book['title']}' — it is currently borrowed.")
        return

    confirm = input(f"Are you sure you want to delete '{book['title']}'? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Deletion cancelled.")
        return

    books.remove(book)
    save_books()
    print(f"Book '{book['title']}' deleted successfully.")

def book_management_menu():
    while True:
        print("\n" + "=" * 40)
        print("Book Management")
        print("=" * 40)
        print("1. Add Book")
        print("2. View Books")
        print("3. Search Book")
        print("4. Update Book")
        print("5. Delete Book")
        print("0. Back to Main Menu")
        print("=" * 40)

        choice = input("Enter your choice: ")

        if choice == "1":
            try:
                add_book()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "2":
            try:
                list_books()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "3":
            try:
                search_books()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "4":
            try:
                update_book()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "5":
            try:
                delete_book()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")

# ========== MEMBER MANAGEMENT ==========

def register_member():
    print("\n" + "-" * 40)
    print("Register New Member")
    print("-" * 40)
    name = input("Enter member name: ").strip()
    if not name:
        print("Member name cannot be empty.")
        return
    email = input("Enter email address: ").strip()
    if not email:
        print("Email address cannot be empty.")
        return
    if not validate_email(email):
        print("Invalid email format. Email must contain '@' and a domain with a dot (e.g., user@example.com).")
        return
    if is_duplicate_email(email):
        print(f"A member with email '{email}' is already registered.")
        return
    phone = input("Enter phone number: ").strip()

    member = {
        "id": get_next_member_id(),
        "name": name,
        "email": email,
        "phone": phone
    }
    members.append(member)
    save_members()
    print(f"Member '{name}' registered successfully with ID {member['id']}.")

def list_members():
    print("\n" + "-" * 60)
    print("All Members")
    print("-" * 60)
    if not members:
        print("No members registered.")
        return
    print(f"{'ID':<5} {'Name':<25} {'Email':<25} {'Phone':<15}")
    print("-" * 60)
    for member in members:
        print(f"{member['id']:<5} {member['name'][:24]:<25} {member['email'][:24]:<25} {member.get('phone', 'N/A')[:14]:<15}")

def search_members():
    print("\n" + "-" * 40)
    print("Search Members")
    print("-" * 40)
    search_term = input("Enter search term (name or email): ").strip().lower()
    if not search_term:
        print("Search term cannot be empty.")
        return

    results = [m for m in members if search_term in m['name'].lower() or search_term in m['email'].lower()]
    if not results:
        print("No members found matching your search.")
        return

    print(f"\nFound {len(results)} member(s):")
    print(f"{'ID':<5} {'Name':<25} {'Email':<25} {'Phone':<15}")
    print("-" * 60)
    for member in results:
        print(f"{member['id']:<5} {member['name'][:24]:<25} {member['email'][:24]:<25} {member.get('phone', 'N/A')[:14]:<15}")

def update_member():
    print("\n" + "-" * 40)
    print("Update Member")
    print("-" * 40)
    member_id = read_int("Enter member ID to update: ")
    if member_id is None:
        return

    member = find_member(member_id)
    if not member:
        print(f"Member with ID {member_id} not found.")
        return

    print(f"Current details: {member['name']} | {member['email']} | {member.get('phone', 'N/A')}")
    print("Leave fields blank to keep current value.")

    name = input(f"New name [{member['name']}]: ").strip()
    if name:
        member['name'] = name

    email = input(f"New email [{member['email']}]: ").strip()
    if email:
        if not validate_email(email):
            print("Invalid email format. Keeping current value.")
        elif is_duplicate_email(email, exclude_id=member_id):
            print(f"Another member with email '{email}' already exists. Keeping current value.")
        else:
            member['email'] = email

    phone = input(f"New phone [{member.get('phone', '')}]: ").strip()
    if phone:
        member['phone'] = phone

    save_members()
    print(f"Member ID {member_id} updated successfully.")

def delete_member():
    print("\n" + "-" * 40)
    print("Delete Member")
    print("-" * 40)
    member_id = read_int("Enter member ID to delete: ")
    if member_id is None:
        return

    member = find_member(member_id)
    if not member:
        print(f"Member with ID {member_id} not found.")
        return

    confirm = input(f"Are you sure you want to delete '{member['name']}'? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Deletion cancelled.")
        return

    members.remove(member)
    save_members()
    print(f"Member '{member['name']}' deleted successfully.")

def member_management_menu():
    while True:
        print("\n" + "=" * 40)
        print("Member Management")
        print("=" * 40)
        print("1. Register Member")
        print("2. View Members")
        print("3. Search Member")
        print("4. Update Member")
        print("5. Delete Member")
        print("0. Back to Main Menu")
        print("=" * 40)

        choice = input("Enter your choice: ")

        if choice == "1":
            try:
                register_member()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "2":
            try:
                list_members()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "3":
            try:
                search_members()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "4":
            try:
                update_member()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "5":
            try:
                delete_member()
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")

# ========== BORROW / RETURN / HISTORY / STATISTICS ==========

def borrow_book():
    print("\n" + "-" * 40)
    print("Borrow Book")
    print("-" * 40)

    member_id = read_int("Enter member ID: ")
    if member_id is None:
        return
    member = find_member(member_id)
    if not member:
        print(f"Member with ID {member_id} not found.")
        return

    book_id = read_int("Enter book ID to borrow: ")
    if book_id is None:
        return
    book = find_book(book_id)
    if not book:
        print(f"Book with ID {book_id} not found.")
        return

    if not book['available']:
        print(f"Book '{book['title']}' is currently borrowed by another member.")
        return

    # Create borrow record
    now = datetime.now()
    due_date = now + timedelta(days=14)
    record = {
        "id": get_next_borrow_record_id(),
        "book_id": book_id,
        "book_title": book['title'],  # Snapshot at time of borrow
        "member_id": member_id,
        "member_name": member['name'],
        "borrowed_date": now.strftime("%Y-%m-%d %H:%M:%S"),
        "due_date": due_date.strftime("%Y-%m-%d %H:%M:%S"),
        "returned": False,
        "returned_date": None,
        "fine": 0
    }
    borrow_records.append(record)
    book['available'] = False
    save_books()
    save_borrow_records()
    print(f"Book '{book['title']}' borrowed by {member['name']} successfully.")
    print(f"Due date: {record['due_date']}")


def return_book():
    print("\n" + "-" * 40)
    print("Return Book")
    print("-" * 40)

    book_id = read_int("Enter book ID to return: ")
    if book_id is None:
        return
    book = find_book(book_id)
    if not book:
        print(f"Book with ID {book_id} not found.")
        return

    # Find active (not returned) borrow record for this book
    active_records = [r for r in borrow_records if r['book_id'] == book_id and not r['returned']]
    if not active_records:
        print(f"Book '{book['title']}' is not currently borrowed or has already been returned.")
        return

    record = active_records[0]

    # Calculate fine if overdue
    now = datetime.now()
    due_date = datetime.strptime(record['due_date'], "%Y-%m-%d %H:%M:%S")
    days_overdue = (now - due_date).days
    fine = max(0, days_overdue) * FINE_PER_DAY

    # Update record
    record['returned'] = True
    record['returned_date'] = now.strftime("%Y-%m-%d %H:%M:%S")
    record['fine'] = fine
    book['available'] = True

    save_books()
    save_borrow_records()

    print(f"Book '{book['title']}' returned successfully.")
    if fine > 0:
        print(f"Book was overdue by {days_overdue} day(s). Fine: ${fine:.2f}")
    else:
        print("Book returned on time. No fine.")


def view_borrowed_books():
    print("\n" + "-" * 70)
    print("Currently Borrowed Books")
    print("-" * 70)

    active_records = [r for r in borrow_records if not r['returned']]
    if not active_records:
        print("No books are currently borrowed.")
        return

    print(f"{'ID':<5} {'Book Title':<30} {'Member':<20} {'Borrowed':<20} {'Due':<20}")
    print("-" * 70)
    for r in active_records:
        # Live title lookup: show current title from books list
        live_title = get_book_live_title(r['book_id']) or r['book_title']
        member_name = get_member_name(r['member_id']) or r['member_name']
        print(f"{r['id']:<5} {live_title[:29]:<30} {member_name[:19]:<20} {str(r['borrowed_date'])[:19]:<20} {str(r['due_date'])[:19]:<20}")


def view_borrow_history():
    print("\n" + "-" * 80)
    print("Borrow History (Past Returns)")
    print("-" * 80)

    # Ask if user wants to filter by member
    filter_member = input("Filter by member ID? (Enter ID or press Enter for all): ").strip()
    filter_member_id = None
    if filter_member:
        try:
            filter_member_id = int(filter_member)
        except ValueError:
            print("Invalid member ID. Showing all records.")

    returned_records = [r for r in borrow_records if r['returned']]
    if filter_member_id is not None:
        returned_records = [r for r in returned_records if r['member_id'] == filter_member_id]

    if not returned_records:
        if filter_member_id is not None:
            print(f"No returned books found for member ID {filter_member_id}.")
        else:
            print("No books have been returned yet.")
        return

    print(f"{'ID':<5} {'Book Title':<30} {'Member':<20} {'Returned':<20} {'Fine':<8}")
    print("-" * 80)
    for r in returned_records:
        live_title = get_book_live_title(r['book_id']) or r['book_title']
        member_name = get_member_name(r['member_id']) or r['member_name']
        ret_date = str(r['returned_date'])[:19] if r['returned_date'] else "N/A"
        fine_str = f"${r['fine']:.2f}" if r['fine'] > 0 else "$0.00"
        print(f"{r['id']:<5} {live_title[:29]:<30} {member_name[:19]:<20} {ret_date:<20} {fine_str:<8}")


def library_statistics():
    print("\n" + "-" * 40)
    print("Library Statistics")
    print("-" * 40)

    total_books = len(books)
    available_books = sum(1 for b in books if b['available'])
    borrowed_books = total_books - available_books
    total_members = len(members)
    active_loans = sum(1 for r in borrow_records if not r['returned'])
    total_fines = sum(r['fine'] for r in borrow_records if r['returned'])
    total_borrows = len(borrow_records)

    print(f"{'Total Books:' :<25} {total_books}")
    print(f"{'Available:' :<25} {available_books}")
    print(f"{'Currently Borrowed:' :<25} {borrowed_books}")
    print(f"{'Total Members:' :<25} {total_members}")
    print(f"{'Active Loans:' :<25} {active_loans}")
    print(f"{'Total Borrows (all time):' :<25} {total_borrows}")
    print(f"{'Total Fines Collected:' :<25} ${total_fines:.2f}")

# ========== MAIN MENU ==========

def display_menu():
    print("\n" + "=" * 50)
    print("Library Management System")
    print("=" * 50)

    print("1. Book Management")
    print("2. Member Management")
    print("3. Borrow Book")
    print("4. Return Book")
    print("5. View Borrowed Books")
    print("6. Borrow History (Past Returns)")
    print("7. Library Statistics")
    print("8. Save Data")
    print("9. Load Data")
    print("0. Exit")

    print("=" * 50)

def main():
    load_books()
    load_members()
    load_borrow_records()

    while True:
        display_menu()
        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                book_management_menu()

            elif choice == "2":
                member_management_menu()

            elif choice == "3":
                borrow_book()

            elif choice == "4":
                return_book()

            elif choice == "5":
                view_borrowed_books()

            elif choice == "6":
                view_borrow_history()

            elif choice == "7":
                library_statistics()

            elif choice == "8":
                save_books()
                save_members()
                save_borrow_records()
                print("Data saved successfully.")

            elif choice == "9":
                load_books()
                load_members()
                load_borrow_records()
                print("Data loaded successfully.")

            elif choice == "0":
                save_books()
                save_members()
                save_borrow_records()
                print("Thank you for using Library Management System.")
                break

            else:
                print("Invalid choice.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()

