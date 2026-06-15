import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import messagebox
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, confusion_matrix

# ==================== 1. MACHINE LEARNING MODEL SETUP ====================

# Expanded Dataset for Better Classification Accuracy
data = {
    'Email_Text': [
        # Phishing Examples (Label: 1)
        "Your account has been suspended. Click here to verify immediately.",
        "Claim your free reward now. Click http://free-reward.xyz to claim.",
        "Update your bank details urgently. Security alert!",
        "You are the lucky winner of a lottery! Click here to get a prize.",
        "Urgent: Login to your account suspended immediately to change password.",
        "Your Netflix subscription has expired. Click here to update your card.",
        "Dear customer, your online banking access is blocked. Click to unlock.",
        "Verify your password immediately or your email will be deleted.",
        
        # Safe/Legitimate Examples (Label: 0)
        "Meeting scheduled for tomorrow at 2 PM. Please be on time.",
        "Project report submitted successfully. Thanks for your contribution.",
        "Class timetable updated for the next semester. Check attached PDF.",
        "Hi, are we still meeting for lunch today?",
        "Your monthly bank statement is ready for download.",
        "The team alignment meeting has been postponed to Friday.",
        "Can you send me the final presentation file by EOD?",
        "Thank you for registering for the upcoming webinar. Here is your link."
    ],
    'Label': [1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
}

df = pd.DataFrame(data)

# Feature Extraction using TF-IDF Vectorizer
vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
X = vectorizer.fit_transform(df['Email_Text'])
y = df['Label']

# Train-Test Split for generating accurate baseline metrics
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
metric_model = MultinomialNB()
metric_model.fit(X_train, y_train)

# Calculate Evaluation Metrics based on test split
y_pred = metric_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

# Final Production Model trained on FULL dataset to eliminate false positives
final_model = MultinomialNB()
final_model.fit(X, y)

# ==================== 2. GUI APPLICATION INTERFACE ====================

def analyze_email():
    """Extracts features from input text and classifies it as Safe or Phishing."""
    email_input = text_box.get("1.0", tk.END).strip()
    
    if not email_input:
        messagebox.showwarning("Input Error", "Please paste or type an email text first!")
        return
    
    # Feature extraction and prediction using the final trained model
    features = vectorizer.transform([email_input])
    prediction = final_model.predict(features)
    
    # Dynamic UI update based on prediction classification
    if prediction[0] == 1:
        result_label.config(text="CLASSIFICATION: 🚨 PHISHING EMAIL DETECTED!", fg="#D32F2F")
        bg_color_panel.config(bg="#FFEBEE") # Soft Red Alert
    else:
        result_label.config(text="CLASSIFICATION: ✅ SAFE / LEGITIMATE EMAIL", fg="#388E3C")
        bg_color_panel.config(bg="#E8F5E9") # Soft Green Success

def show_metrics():
    """Displays Model Accuracy and Confusion Matrix in a dialog box."""
    metrics_info = (
        f"--- Model Performance Metrics ---\n\n"
        f"Overall Accuracy: {accuracy * 100:.2f}%\n\n"
        f"Confusion Matrix:\n"
        f"True Negatives (Correct Safe): {cm[0][0]}\n"
        f"False Positives (Incorrect Phishing): {cm[0][1]}\n"
        f"False Negatives (Incorrect Safe): {cm[1][0]}\n"
        f"True Positives (Correct Phishing): {cm[1][1]}"
    )
    messagebox.showinfo("Model Evaluation Metrics", metrics_info)

# Application Main Window Configurations
root = tk.Tk()
root.title("Phishing Email Detector - ML Core System")
root.geometry("600x520")
root.configure(bg="#FAFAFA")

# UI Headers
heading = tk.Label(root, text="Phishing Email Detection System", font=("Arial", 16, "bold"), bg="#FAFAFA", fg="#212121")
heading.pack(pady=15)

instruction = tk.Label(root, text="Enter the email text content below to check classification status:", font=("Arial", 10), bg="#FAFAFA", fg="#757575")
instruction.pack(pady=2)

# Text Entry Area
text_box = tk.Text(root, height=7, width=60, font=("Arial", 11), bd=1, relief="solid")
text_box.pack(pady=10)

# Main Action Button for Classification
check_btn = tk.Button(root, text="Analyze Email Classification", font=("Arial", 11, "bold"), bg="#0D47A1", fg="white", bd=0, padx=20, pady=10, cursor="hand2", command=analyze_email)
check_btn.pack(pady=10)

# Output Classification Results Display Panel
bg_color_panel = tk.Frame(root, bg="#ECEFF1", bd=1, relief="solid", padx=20, pady=15)
bg_color_panel.pack(fill="x", padx=40, pady=10)

result_label = tk.Label(bg_color_panel, text="SYSTEM STATUS: Ready / Waiting for Input...", font=("Arial", 12, "bold"), bg=bg_color_panel["bg"], fg="#455A64")
result_label.pack()

# Requirement 4 Button: Display Model Metrics & Confusion Matrix
metrics_btn = tk.Button(root, text="View Model Accuracy & Confusion Matrix", font=("Arial", 10, "underline"), bg="#FAFAFA", fg="#1565C0", bd=0, cursor="hand2", command=show_metrics)
metrics_btn.pack(pady=15)

# App Footer
footer = tk.Label(root, text="Core Architecture: Scikit-Learn | GUI Framework: Tkinter", font=("Arial", 8), bg="#FAFAFA", fg="#9E9E9E")
footer.pack(side="bottom", pady=10)

# Initialize Window Application Loop
root.mainloop()