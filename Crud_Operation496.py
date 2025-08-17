import tkinter as tk
from tkinter import messagebox, ttk
from pymongo import MongoClient

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["SportsDB"]
collection = db["Matches"]

# GUI window
root = tk.Tk()
root.title("Match Scorecard Manager")
root.geometry("1150x600")
root.config(bg="#f0f8ff")  # Light blue background

# Labels & Entries
frame_form = tk.Frame(root, pady=10, bg="#f0f8ff")
frame_form.pack()

tk.Label(frame_form, text="Match Name:", bg="#f0f8ff", fg="#1f305e", font=("Helvetica", 12, "bold")).grid(row=0, column=0, padx=5, pady=5, sticky="e")
match_entry = tk.Entry(frame_form, width=30, font=("Helvetica", 12))
match_entry.grid(row=0, column=1, padx=5, pady=5)

# Team A inputs
teamA_frame = tk.LabelFrame(frame_form, text="Team A", padx=10, pady=10, bg="#e6f2ff", fg="#004080", font=("Helvetica", 12, "bold"))
teamA_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")

tk.Label(teamA_frame, text="Runs:", bg="#e6f2ff", font=("Helvetica", 11)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
teamA_entry = tk.Entry(teamA_frame, width=20, font=("Helvetica", 11))
teamA_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(teamA_frame, text="Wickets:", bg="#e6f2ff", font=("Helvetica", 11)).grid(row=0, column=2, padx=5, pady=5, sticky="e")
teamA_wkts_entry = tk.Entry(teamA_frame, width=20, font=("Helvetica", 11))
teamA_wkts_entry.grid(row=0, column=3, padx=5, pady=5)

# Team B inputs
teamB_frame = tk.LabelFrame(frame_form, text="Team B", padx=10, pady=10, bg="#ffe6f2", fg="#800040", font=("Helvetica", 12, "bold"))
teamB_frame.grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")

tk.Label(teamB_frame, text="Runs:", bg="#ffe6f2", font=("Helvetica", 11)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
teamB_entry = tk.Entry(teamB_frame, width=20, font=("Helvetica", 11))
teamB_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(teamB_frame, text="Wickets:", bg="#ffe6f2", font=("Helvetica", 11)).grid(row=0, column=2, padx=5, pady=5, sticky="e")
teamB_wkts_entry = tk.Entry(teamB_frame, width=20, font=("Helvetica", 11))
teamB_wkts_entry.grid(row=0, column=3, padx=5, pady=5)

# Overs input
tk.Label(frame_form, text="Overs:", bg="#f0f8ff", fg="#1f305e", font=("Helvetica", 12, "bold")).grid(row=3, column=0, padx=5, pady=5, sticky="e")
overs_entry = tk.Entry(frame_form, width=30, font=("Helvetica", 12))
overs_entry.grid(row=3, column=1, padx=5, pady=5)

# Treeview for matches
frame_table = tk.Frame(root, bg="#f0f8ff")
frame_table.pack(fill="both", expand=True, padx=10, pady=10)

columns = ("match", "teamA", "teamA_wkts", "teamB", "teamB_wkts", "overs", "winner")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=12)

headings = {
    "match": "Match",
    "teamA": "Team A Runs",
    "teamA_wkts": "Team A Wickets",
    "teamB": "Team B Runs",
    "teamB_wkts": "Team B Wickets",
    "overs": "Overs",
    "winner": "Winner"
}
for col in columns:
    tree.heading(col, text=headings[col])
    tree.column(col, width=150, anchor="center")

tree.pack(fill="both", expand=True)

# Functions
def calculate_winner(teamA, teamB, teamA_name="Team A", teamB_name="Team B"):
    try:
        teamA = int(teamA)
        teamB = int(teamB)
        if teamA > teamB:
            return teamA_name
        elif teamB > teamA:
            return teamB_name
        else:
            return "Draw"
    except:
        return "Unknown"

def refresh_table():
    for row in tree.get_children():
        tree.delete(row)
    for r in collection.find():
        winner = r.get('winner', calculate_winner(r.get('teamA','0'), r.get('teamB','0'), r.get('teamA_name','Team A'), r.get('teamB_name','Team B')))
        tree.insert("", "end", values=(
            r.get('match',''),
            r.get('teamA',''),
            r.get('teamA_wkts',''),
            r.get('teamB',''),
            r.get('teamB_wkts',''),
            r.get('overs',''),
            winner
        ))

# CRUD functions
def add_match():
    match = match_entry.get()
    teamA = teamA_entry.get()
    teamA_wkts = teamA_wkts_entry.get()
    teamB = teamB_entry.get()
    teamB_wkts = teamB_wkts_entry.get()
    overs = overs_entry.get()
    winner = calculate_winner(teamA, teamB, "Team A", "Team B")

    if not match:
        messagebox.showwarning("Input Error", "Match name is required")
        return

    collection.insert_one({
        'match': match,
        'teamA': teamA,
        'teamA_wkts': teamA_wkts,
        'teamB': teamB,
        'teamB_wkts': teamB_wkts,
        'overs': overs,
        'winner': winner
    })
    refresh_table()

def update_match():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Row", "Please select a match to update")
        return
    match_id = tree.item(selected[0])['values'][0]
    teamA = teamA_entry.get()
    teamA_wkts = teamA_wkts_entry.get()
    teamB = teamB_entry.get()
    teamB_wkts = teamB_wkts_entry.get()
    overs = overs_entry.get()
    winner = calculate_winner(teamA, teamB, "Team A", "Team B")

    collection.update_one({'match': match_id}, {'$set':{
        'teamA': teamA,
        'teamA_wkts': teamA_wkts,
        'teamB': teamB,
        'teamB_wkts': teamB_wkts,
        'overs': overs,
        'winner': winner
    }})
    refresh_table()

def delete_match():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Row", "Please select a match to delete")
        return
    match_id = tree.item(selected[0])['values'][0]
    collection.delete_one({'match': match_id})
    refresh_table()

# Buttons
frame_buttons = tk.Frame(root, pady=10, bg="#f0f8ff")
frame_buttons.pack()

btn_style = {"width":16, "font":("Helvetica", 12, "bold")}

tk.Button(frame_buttons, text="Add Match", command=add_match, bg="#4CAF50", fg="white", **btn_style).grid(row=0, column=0, padx=5)
tk.Button(frame_buttons, text="Update Match", command=update_match, bg="#2196F3", fg="white", **btn_style).grid(row=0, column=1, padx=5)
tk.Button(frame_buttons, text="Delete Match", command=delete_match, bg="#f44336", fg="white", **btn_style).grid(row=0, column=2, padx=5)
tk.Button(frame_buttons, text="Refresh", command=refresh_table, bg="#FF9800", fg="white", **btn_style).grid(row=0, column=3, padx=5)

refresh_table()
root.mainloop()
