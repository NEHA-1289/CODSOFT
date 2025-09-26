import tkinter as tk
from tkinter import messagebox

# Function to perform calculation
def calculate():
    try:
        num1 = float(entry1.get())
        num2 = float(entry2.get())
        operation = operation_var.get()

        if operation == "Add (+)":
            result = num1 + num2
        elif operation == "Subtract (-)":
            result = num1 - num2
        elif operation == "Multiply (×)":
            result = num1 * num2
        elif operation == "Divide (÷)":
            if num2 == 0:
                messagebox.showerror("Error", "Division by zero is not allowed!")
                return
            result = num1 / num2
        else:
            messagebox.showerror("Error", "Please select an operation.")
            return

        result_label.config(text=f"Result: {result}")
    except ValueError:
        messagebox.showerror("Error", "Please enter valid numbers.")

# Main window
root = tk.Tk()
root.title("Simple Calculator")
root.geometry("300x250")
root.config(bg="#f4f4f4")

# Number inputs
tk.Label(root, text="Enter first number:", bg="#f4f4f4").pack(pady=5)
entry1 = tk.Entry(root, width=20, justify="center")
entry1.pack(pady=5)

tk.Label(root, text="Enter second number:", bg="#f4f4f4").pack(pady=5)
entry2 = tk.Entry(root, width=20, justify="center")
entry2.pack(pady=5)

# Operation choice
operation_var = tk.StringVar()
operation_var.set("Select Operation")

operations = ["Add (+)", "Subtract (-)", "Multiply (×)", "Divide (÷)"]
tk.OptionMenu(root, operation_var, *operations).pack(pady=10)

# Calculate button
tk.Button(root, text="Calculate", command=calculate, bg="#4CAF50", fg="white", width=15).pack(pady=10)

# Result display
result_label = tk.Label(root, text="Result: ", bg="#f4f4f4", font=("Arial", 12, "bold"))
result_label.pack(pady=10)

root.mainloop()
