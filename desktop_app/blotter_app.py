import tkinter as tk
from tkinter import ttk, messagebox
import requests
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------------- API Endpoints ---------------- #
API = "http://localhost:4000/api/blotter"
AUTH_API = "http://localhost:4000/api/auth/login"

# ---------------- Root Window ---------------- #
root = tk.Tk()
root.title("Barangay Blotter System")
root.geometry("1300x700")
root.resizable(False, False)

# ---------------- Global Variables ---------------- #
current_data = []
selected_incident = tk.StringVar()
incident_types = ["All"]

# ---------------- Login Frame ---------------- #
login_frame = tk.Frame(root, bg="#ecf0f1")
login_frame.pack(fill="both", expand=True)

tk.Label(login_frame, text="Barangay Blotter Login", font=("Helvetica", 24), bg="#ecf0f1").pack(pady=50)

tk.Label(login_frame, text="Username:", bg="#ecf0f1", font=("Helvetica", 14)).pack(pady=5)
username_entry = tk.Entry(login_frame, font=("Helvetica", 14))
username_entry.pack(pady=5)

tk.Label(login_frame, text="Password:", bg="#ecf0f1", font=("Helvetica", 14)).pack(pady=5)
password_entry = tk.Entry(login_frame, show="*", font=("Helvetica", 14))
password_entry.pack(pady=5)

def login():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    if not username or not password:
        messagebox.showwarning("Input Required", "Please enter username and password")
        return
    try:
        res = requests.post(AUTH_API, json={"username": username, "password": password})
        if res.status_code == 200:
            # Hide login frame and show main app
            login_frame.pack_forget()
            main_app_frame.pack(fill="both", expand=True)
            load_records()
            update_dropdown()
        else:
            messagebox.showerror("Login Failed", res.json().get("message", "Invalid username or password"))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to login:\n{e}")

tk.Button(login_frame, text="Login", font=("Helvetica", 14), bg="#3498db", fg="white", width=15, command=login).pack(pady=20)

# ---------------- Main App Frame ---------------- #
main_app_frame = tk.Frame(root, bg="#ecf0f1")

# ---------------- Sidebar ---------------- #
sidebar = tk.Frame(main_app_frame, width=220, bg="#2c3e50")
sidebar.pack(side="left", fill="y")

def show_frame(frame):
    for f in (add_frame, view_frame, analytics_frame):
        f.pack_forget()
    frame.pack(side="right", fill="both", expand=True)

btn_style = {"font": ("Helvetica", 12), "fg": "white", "bg": "#34495e", "width": 20, "relief": "flat"}

tk.Button(sidebar, text="Add Incident", command=lambda: show_frame(add_frame), **btn_style).pack(pady=15)
tk.Button(sidebar, text="View Records", command=lambda: show_frame(view_frame), **btn_style).pack(pady=15)
tk.Button(sidebar, text="Analytics", command=lambda: show_frame(analytics_frame), **btn_style).pack(pady=15)

# ---------------- Add Incident Frame ---------------- #
add_frame = tk.Frame(main_app_frame, padx=30, pady=30, bg="#ecf0f1")

fields = ["Incident Type", "Location", "Date (YYYY-MM-DD)", "Time (HH:MM)", "Description"]
entries = {}

for i, f in enumerate(fields):
    tk.Label(add_frame, text=f, bg="#ecf0f1", font=("Helvetica", 12)).grid(row=i, column=0, sticky="e", pady=5)
    if f == "Description":
        entries[f] = tk.Text(add_frame, width=50, height=5, font=("Helvetica", 12))
        entries[f].grid(row=i, column=1, pady=5)
    else:
        entries[f] = tk.Entry(add_frame, font=("Helvetica", 12))
        entries[f].grid(row=i, column=1, pady=5)

def clear_entries():
    for k, v in entries.items():
        if k == "Description":
            v.delete("1.0", "end")
        else:
            v.delete(0, "end")

def add_record():
    data = {k.lower().replace(" ", "_"): (v.get() if isinstance(v, tk.Entry) else v.get("1.0", "end").strip()) 
            for k, v in entries.items()}
    try:
        res = requests.post(API, json=data)
        if res.status_code in (200, 201):
            messagebox.showinfo("Success", "Record Added!")
            clear_entries()
            load_records()
            update_dropdown()
        else:
            messagebox.showerror("Error", f"Failed to add record:\n{res.text}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to add record:\n{e}")

tk.Button(add_frame, text="Add Incident", font=("Helvetica", 12), bg="#27ae60", fg="white", command=add_record).grid(row=len(fields), column=1, pady=20)

# ---------------- View Records Frame ---------------- #
view_frame = tk.Frame(main_app_frame, padx=20, pady=20, bg="#ecf0f1")

tree = ttk.Treeview(view_frame, columns=("ID", "Type", "Location", "Date", "Time", "Description"), show="headings", height=20)
tree.pack(fill="both", expand=True, pady=10)

for col in ("ID", "Type", "Location", "Date", "Time", "Description"):
    tree.heading(col, text=col)
    tree.column(col, width=150, anchor="center")

def load_records():
    global current_data
    try:
        res = requests.get(API)
        current_data = res.json()
        if not isinstance(current_data, list):
            current_data = []

        for row in tree.get_children():
            tree.delete(row)
        for r in current_data:
            tree.insert("", "end", values=(r.get("id",""),
                                           r.get("incident_type",""),
                                           r.get("location",""),
                                           r.get("date",""),
                                           r.get("time",""),
                                           r.get("description","")))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load records:\n{e}")

# ---------------- CRUD ---------------- #
def delete_record():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to delete")
        return
    record_id = tree.item(selected[0])['values'][0]
    try:
        res = requests.delete(f"{API}/{record_id}")
        if res.status_code == 200:
            messagebox.showinfo("Deleted", "Record deleted successfully")
            load_records()
            update_dropdown()
        else:
            messagebox.showerror("Error", f"Failed to delete record:\n{res.text}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to delete record:\n{e}")

def edit_record():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to edit")
        return
    record = tree.item(selected[0])['values']

    # Populate Add Frame with selected record
    for i, f in enumerate(fields):
        if f == "Description":
            entries[f].delete("1.0", "end")
            entries[f].insert("1.0", record[i+1])
        else:
            entries[f].delete(0, "end")
            entries[f].insert(0, record[i+1])

    show_frame(add_frame)

    def update_record():
        data = {k.lower().replace(" ", "_"): (v.get() if isinstance(v, tk.Entry) else v.get("1.0", "end").strip()) 
                for k, v in entries.items()}
        try:
            res = requests.put(f"{API}/{record[0]}", json=data)
            if res.status_code == 200:
                messagebox.showinfo("Updated", "Record updated successfully")
                clear_entries()
                load_records()
                update_dropdown()
            else:
                messagebox.showerror("Error", f"Failed to update record:\n{res.text}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update record:\n{e}")

    # Update button override
    tk.Button(add_frame, text="Update Record", font=("Helvetica", 12), bg="#f39c12", fg="white", command=update_record).grid(row=len(fields)+1, column=1, pady=10)

tk.Button(view_frame, text="Delete Selected", font=("Helvetica", 12), bg="#e74c3c", fg="white", command=delete_record).pack(pady=10)
tk.Button(view_frame, text="Edit Selected", font=("Helvetica", 12), bg="#f39c12", fg="white", command=edit_record).pack(pady=5)
tk.Button(view_frame, text="Refresh Records", font=("Helvetica", 12), bg="#3498db", fg="white", command=load_records).pack(pady=5)

# ---------------- Analytics Frame ---------------- #
analytics_frame = tk.Frame(main_app_frame, padx=20, pady=20, bg="#ecf0f1")

incident_menu = ttk.Combobox(analytics_frame, textvariable=selected_incident, values=incident_types, state="readonly", font=("Helvetica", 12))
incident_menu.pack(pady=10)
selected_incident.set("All")

fig, ax = plt.subplots(figsize=(9,5))
canvas = FigureCanvasTkAgg(fig, master=analytics_frame)
canvas.get_tk_widget().pack(pady=10)

def update_dropdown():
    global incident_types
    types = set(r["incident_type"] for r in current_data)
    incident_types = ["All"] + sorted(list(types))
    incident_menu["values"] = incident_types

def draw_graph():
    ax.clear()
    choice = selected_incident.get()
    if choice == "All":
        counter = Counter(r["incident_type"] for r in current_data)
        if counter:
            labels, counts = zip(*counter.most_common())
            ax.bar(labels, counts, color="skyblue")
            ax.set_title("All Incidents by Type")
            ax.set_ylabel("Count")
        else:
            ax.set_title("No data available")
    else:
        loc_counter = Counter(r["location"] for r in current_data if r["incident_type"] == choice)
        if loc_counter:
            labels, counts = zip(*loc_counter.most_common())
            ax.bar(labels, counts, color="lightgreen")
            ax.set_title(f"'{choice}' Incident by Location")
            ax.set_ylabel("Count")
        else:
            ax.set_title(f"No data for '{choice}'")
    ax.set_xlabel("Locations / Types")
    plt.xticks(rotation=45)
    canvas.draw()

tk.Button(analytics_frame, text="Update Graph", font=("Helvetica", 12), bg="#3498db", fg="white", command=draw_graph).pack(pady=5)

# ---------------- Show Default Page ---------------- #
show_frame(add_frame)

root.mainloop()
