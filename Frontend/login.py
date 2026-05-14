import sqlite3
import customtkinter as ctk

# Connect to database (creates file if not exists)
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Create table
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



from PIL import Image

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("500x650")
app.title("Login & Signup UI")

# ===== BACKGROUND =====
app.configure(fg_color="#6C8CD5")

# ===== CARD =====
card = ctk.CTkFrame(app, width=350, height=580,
                    corner_radius=15, fg_color="white")
card.place(relx=0.5, rely=0.5, anchor="center")

# ===== HEADER IMAGE =====
img = ctk.CTkImage(Image.open("header.png"), size=(350, 180))
img_label = ctk.CTkLabel(card, image=img, text="")
img_label.pack()

# ===== SWITCH FUNCTION =====
def switch_frame(frame_func):
    for widget in card.winfo_children()[1:]:  # keep image
        widget.destroy()
    frame_func()

# ================= LOGIN PAGE =================
def login_page():
    title = ctk.CTkLabel(card, text="USER LOGIN",
                         font=("Arial", 20, "bold"),
                         text_color="#2C3E50")
    title.pack(pady=(15, 10))

    username = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="User name")
    username.pack(pady=10)

    password = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="Password",
                            show="*")
    password.pack(pady=10)

    options = ctk.CTkFrame(card, fg_color="transparent")
    options.pack(fill="x", padx=40, pady=5)

    remember = ctk.CTkCheckBox(options, text="Remember me")
    remember.pack(side="left")

    forgot = ctk.CTkLabel(options, text="Forgot password?",
                          text_color="blue")
    forgot.pack(side="right")

    login_btn = ctk.CTkButton(card, text="Log in",
                              width=200, height=35,
                              corner_radius=10,
                              fg_color="#3B5EDB")
    login_btn.pack(pady=20)

    switch_btn = ctk.CTkButton(card,
                               text="Don't have an account? Sign Up",
                               fg_color="transparent",
                               text_color="blue",
                               command=lambda: switch_frame(signup_page))
    switch_btn.pack()

# ================= SIGNUP PAGE =================
def signup_page():
    title = ctk.CTkLabel(card, text="CREATE ACCOUNT",
                         font=("Arial", 20, "bold"),
                         text_color="#2C3E50")
    title.pack(pady=(15, 10))

    name = ctk.CTkEntry(card, width=250, height=35,
                        corner_radius=20,
                        placeholder_text="Full Name")
    name.pack(pady=8)

    email = ctk.CTkEntry(card, width=250, height=35,
                         corner_radius=20,
                         placeholder_text="Email")
    email.pack(pady=8)

    username = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="Username")
    username.pack(pady=8)

    password = ctk.CTkEntry(card, width=250, height=35,
                            corner_radius=20,
                            placeholder_text="Password",
                            show="*")
    password.pack(pady=8)

    confirm = ctk.CTkEntry(card, width=250, height=35,
                           corner_radius=20,
                           placeholder_text="Confirm Password",
                           show="*")
    confirm.pack(pady=8)

    terms = ctk.CTkCheckBox(card, text="I agree to Terms")
    terms.pack(pady=10)

    signup_btn = ctk.CTkButton(card, text="Sign Up",
                               width=200, height=35,
                               corner_radius=10,
                               fg_color="#3B5EDB")
    signup_btn.pack(pady=15)

    switch_btn = ctk.CTkButton(card,
                               text="Already have an account? Login",
                               fg_color="transparent",
                               text_color="blue",
                               command=lambda: switch_frame(login_page))
    switch_btn.pack()

# ===== START WITH LOGIN =====
login_page()

# ===== FOOTER =====
footer = ctk.CTkLabel(app,
                      text="Designed by You 😎",
                      text_color="white")
footer.place(relx=0.5, rely=0.96, anchor="center")

app.mainloop()