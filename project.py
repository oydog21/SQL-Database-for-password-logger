import sqlite3
import bcrypt
import getpass

DB_NAME = "passwords.db"
conn = sqlite3.connect(DB_NAME)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT UNIQUE NOT NULL,
          password_hash BLOB NOT NULL
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS entries (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          site TEXT NOT NULL,
          username TEXT NOT NULL,
          password TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

def register_user():
    username = input("Choose a username: ")
    password = getpass.getpass("Choose a password: ").encode()

    hashed = bcrypt.hashpw(password, bcrypt.gensalt())
    try:
        c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hashed))
        conn.commit()
        print("Registration Complete")
    except sqlite3.IntegrityError:
        print("Username already taken. Try a different one.\n")

def login_user():
    username  = input("Username: ")
    password = getpass.getpass("Password: ").encode()


    c.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
    result = c.fetchone()

    if result and bcrypt.checkpw(password, result[1]):
        print("Login successful!\n")
        return result[0]
    else:
        print("Invalid username or password.\n")
        return None

def add_entry(user_id):
    site = input("Website/App: ")
    user = input("Username/Email: ")
    pw = getpass.getpass("Password to save: ")

    c.execute(
        "INSERT INTO entries (user_id, site, username, password) VALUES (?, ?, ?, ?)",
        (user_id, site, user, pw)
    )
    conn.commit()
    print("Password Saved!\n")

def view_entries(user_id):
    c.execute("SELECT id, site, username, password FROM entries WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    if not rows:
        print("No saved passwords.\n")
        return
    
    print("\nSaved passwords.\n")
    print("-" * 40)
    for row in rows:
        print(f"[{row[0]}] {row[1]} - {row[2]} - {row[3]}")
    print()

def delete_entry(user_id):
    entry_id = input("Enter ID of entry to delete: ")

    c.execute("DELETE FROM entries WHERE id = ? AND user_id = ?", (entry_id, user_id))
    conn.commit()

    if c.rowcount > 0:
        print("Entry deleted")
    else:
        print("Invalid entry ID.\n")
    
def main_menu(user_id):
    while True:
        print("\nPassword Manager Menu")
        print("[1] Add Password")
        print("[2] View Passwords")
        print("[3] Delete Password")
        print("[4] Logout")

        choice = input("Choose an option: ")

        if choice == "1":
            add_entry(user_id)
        elif choice == "2":
            view_entries(user_id)
        elif choice == "3":
            delete_entry(user_id)
        elif choice == "4":
            print("Logged out.\n")
            break
        else:
            print("Invalid Option.\n")

def main():
    while True:
        print("\nWelcome to the Password Manager")
        print("[1] Register")
        print("[2] Login")
        print("[3] Exit")

        choice = input("Choose an option: ")

        if choice == '1':
            register_user()
        elif choice == '2':
            user_id = login_user()
            if user_id:
                main_menu(user_id)
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid option.\n")
        
if __name__ == "__main__":
    main()





