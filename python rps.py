import tkinter as tk
import random

# Game logic
def get_computer_choice():
    return random.choice(["Rock", "Paper", "Scissors"])

def play(user_choice):
    computer_choice = get_computer_choice()
    result = ""

    if user_choice == computer_choice:
        result = "It's a Tie!"
    elif (user_choice == "Rock" and computer_choice == "Scissors") or \
         (user_choice == "Scissors" and computer_choice == "Paper") or \
         (user_choice == "Paper" and computer_choice == "Rock"):
        result = "You Win!"
        scores["user"] += 1
    else:
        result = "Computer Wins!"
        scores["computer"] += 1

    # Update labels
    user_label.config(text=f"Your Choice: {user_choice}")
    comp_label.config(text=f"Computer's Choice: {computer_choice}")
    result_label.config(text=result)
    score_label.config(text=f"Score -> You: {scores['user']} | Computer: {scores['computer']}")

def reset_game():
    scores["user"] = 0
    scores["computer"] = 0
    user_label.config(text="Your Choice: ")
    comp_label.config(text="Computer's Choice: ")
    result_label.config(text="Result: ")
    score_label.config(text="Score -> You: 0 | Computer: 0")

# Tkinter setup
root = tk.Tk()
root.title("Rock-Paper-Scissors Game")
root.geometry("400x350")
root.config(bg="#f4f4f4")

scores = {"user": 0, "computer": 0}

# Title
title_label = tk.Label(root, text="Rock-Paper-Scissors 🎮", font=("Arial", 16, "bold"), bg="#f4f4f4")
title_label.pack(pady=10)

# Choice buttons
button_frame = tk.Frame(root, bg="#f4f4f4")
button_frame.pack(pady=10)

rock_btn = tk.Button(button_frame, text="Rock 🪨", width=10, command=lambda: play("Rock"))
paper_btn = tk.Button(button_frame, text="Paper 📄", width=10, command=lambda: play("Paper"))
scissors_btn = tk.Button(button_frame, text="Scissors ✂️", width=10, command=lambda: play("Scissors"))

rock_btn.grid(row=0, column=0, padx=5)
paper_btn.grid(row=0, column=1, padx=5)
scissors_btn.grid(row=0, column=2, padx=5)

# Labels for game info
user_label = tk.Label(root, text="Your Choice: ", font=("Arial", 12), bg="#f4f4f4")
user_label.pack()

comp_label = tk.Label(root, text="Computer's Choice: ", font=("Arial", 12), bg="#f4f4f4")
comp_label.pack()

result_label = tk.Label(root, text="Result: ", font=("Arial", 14, "bold"), fg="blue", bg="#f4f4f4")
result_label.pack(pady=10)

score_label = tk.Label(root, text="Score -> You: 0 | Computer: 0", font=("Arial", 12, "bold"), bg="#f4f4f4")
score_label.pack()

# Reset button
reset_btn = tk.Button(root, text="Reset Game 🔄", command=reset_game)
reset_btn.pack(pady=10)

# Run the app
root.mainloop()
