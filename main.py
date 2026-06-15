from tkinter import *
import re

def check_password_strength():
    user_password = password_input.get()
    points = 0

    if len(user_password) >= 8:
        points += 1

    if re.search("[A-Z]", user_password):
        points += 1

    if re.search("[a-z]", user_password):
        points += 1

    if re.search("[0-9]", user_password):
        points += 1

    if re.search("[^A-Za-z0-9]", user_password):
        points += 1


    if points <= 2:
        output_label.config(text="Status: Weak", fg="red")
    elif points <= 4:
        output_label.config(text="Status: Medium", fg="orange")
    else:
        output_label.config(text="Status: Strong", fg="green")

app = Tk()
app.title("Password Analyzer")
app.geometry("400x250")

title_lbl = Label(app, text="Enter Your Password:", font=("Arial", 11))
title_lbl.pack(pady=15)

password_input = Entry(app, width=30, font=("Arial", 11), bd=1, relief="solid")
password_input.pack(pady=5)

check_btn = Button(app, text="Check Strength", font=("Arial", 10), command=check_password_strength)
check_btn.pack(pady=15)

output_label = Label(app, text="", font=("Arial", 12, "bold"))
output_label.pack(pady=10)

app.mainloop()