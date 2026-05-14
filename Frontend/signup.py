import customtkinter as ctk
from PIL import Image
import sqlite3
import hashlib
from tkinter import messagebox

# ================= DATABASE =================
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    username TEXT UNIQUE,
    password TEXT
)
""")
conn.commit()

# ================= HASH FUNCTION =================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ================= APP =================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("500x650")
app.title("Login & Signup UI")

# ================= BACKGROUND IMAGE =================
bg_image = ctk.CTkImage(Image.open("background.jpg"), size=(1600, 1000))
bg_label = ctk.CTkLabel(app, image=bg_image, text="")
bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# ================= CARD =================
card = ctk.CTkFrame(app, width=350, height=580,
                    corner_radius=15, fg_color="white")
card.place(relx=0.5, rely=0.5, anchor="center")

# ================= IMAGE =================
img = ctk.CTkImage(Image.open("logo.png"), size=(350, 180))
img_label = ctk.CTkLabel(card, image=img, text="")
img_label.pack()

# ================= SWITCH =================
def switch_frame(frame):
    for widget in card.winfo_children()[1:]:
        widget.destroy()
    frame()

# ================= SIGNUP FUNCTION =================
def register_user():
    if password.get() != confirm.get():
        messagebox.showerror("Error", "Passwords do not match ❌")
        return

    try:
        hashed = hash_password(password.get())

        cursor.execute("INSERT INTO users (name, email, username, password) VALUES (?, ?, ?, ?)",
                       (name.get(), email.get(), username.get(), hashed))
        conn.commit()

        messagebox.showinfo("Success", "Account created successfully ✅")
        switch_frame(login_page)

    except:
        messagebox.showerror("Error", "Username already exists ❌")

# ================= LOGIN FUNCTION =================
def login_user():
    hashed = hash_password(password.get())

    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                   (username.get(), hashed))
    user = cursor.fetchone()

    if user:
        messagebox.showinfo("Success", f"Welcome {user[1]} 🎉")
    else:
        messagebox.showerror("Error", "Invalid credentials ❌")

# ================= LOGIN PAGE =================
def login_page():
    global username, password

    title = ctk.CTkLabel(card, text="USER LOGIN",
                         font=("Arial", 20, "bold"),
                         text_color="#2C3E50")
    title.pack(pady=(15, 10))

    username = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="Username")
    username.pack(pady=10)

    password = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="Password",
                            show="*")
    password.pack(pady=10)

    login_btn = ctk.CTkButton(card, text="Log in",
                              command=login_user,
                              width=200)
    login_btn.pack(pady=20)

    switch_btn = ctk.CTkButton(card,
                               text="Don't have an account? Sign Up",
                               fg_color="transparent",
                               text_color="blue",
                               command=lambda: switch_frame(signup_page))
    switch_btn.pack()

# ================= SIGNUP PAGE =================
def signup_page():
    global name, email, username, password, confirm

    title = ctk.CTkLabel(card, text="CREATE ACCOUNT",
                         font=("Arial", 20, "bold"),
                         text_color="#2C3E50")
    title.pack(pady=(15, 10))

    name = ctk.CTkEntry(card, width=250, placeholder_text="Full Name")
    name.pack(pady=8)

    email = ctk.CTkEntry(card, width=250, placeholder_text="Email")
    email.pack(pady=8)

    username = ctk.CTkEntry(card, width=250, placeholder_text="Username")
    username.pack(pady=8)

    password = ctk.CTkEntry(card, width=250, placeholder_text="Password", show="*")
    password.pack(pady=8)

    confirm = ctk.CTkEntry(card, width=250, placeholder_text="Confirm Password", show="*")
    confirm.pack(pady=8)

    signup_btn = ctk.CTkButton(card, text="Sign Up",
                               command=register_user,
                               width=200)
    signup_btn.pack(pady=15)

    switch_btn = ctk.CTkButton(card,
                               text="Already have an account? Login",
                               fg_color="transparent",
                               text_color="blue",
                               command=lambda: switch_frame(login_page))
    switch_btn.pack()

# ================= START =================
login_page()

footer = ctk.CTkLabel(app,
                      text="Welcome 😎",
                      text_color="white")
footer.place(relx=0.5, rely=0.96, anchor="center")

app.mainloop()