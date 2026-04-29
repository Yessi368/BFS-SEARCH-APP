import sqlite3
import customtkinter as ctk 
from collections import deque
import os 
import csv
import time
from tkinter import filedialog, messagebox 

app = ctk.CTk()
app.title("BFS Search ")
app.geometry("800x650")

# Database setup
conn = sqlite3.connect('search.db')
cursor = conn.cursor()

# Global variables
foods = []
graph = {}

def build_graph_optimized(data_list):
    new_graph = {}
    first_word_map = {}
    for item in data_list:
        if not item: continue
        # Handle cases where item might not be a string
        val = str(item)
        parts = val.split()
        first = parts[0].lower() if parts else ""
        if first not in first_word_map:
            first_word_map[first] = []
        first_word_map[first].append(val)
    
    for item in data_list:
        val = str(item)
        parts = val.split()
        first = parts[0].lower() if parts else ""
        new_graph[val] = first_word_map.get(first, [])
    return new_graph

def open_file():
    global foods, graph
    file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if not file_path: return
    
    try:
        # UI Feedback
        display_box.configure(state="normal")
        display_box.delete("0.0", "end")
        display_box.insert("0.0", "⏳ Loading File...")
        app.update()

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            # Use a list to ensure we can iterate twice if needed
            reader = list(csv.reader(f))
            if not reader:
                raise ValueError("The CSV file is empty.")
            
            headers = reader[0]
            data_rows = reader[1:]

            # --- SAFER SQL GENERATION ---
            cursor.execute("DROP TABLE IF EXISTS search")
            
            # Create columns: Escaping header names with double quotes for safety
            col_names = []
            for h in headers:
                col_names.append(f'"{h}" TEXT')
            col_string = ", ".join(col_names)
            
            cursor.execute(f"CREATE TABLE search ({col_string})")
            
            # Create placeholders: ?, ?, ?
            placeholders_list = []
            for _ in headers:
                placeholders_list.append("?")
            placeholders = ", ".join(placeholders_list)
            
            # Bulk insert
            cursor.executemany(f"INSERT INTO search VALUES ({placeholders})", data_rows)
            conn.commit()

        # Load for BFS
        cursor.execute("SELECT * FROM search")
        rows = cursor.fetchall()
        
        display_box.delete("0.0", "end")
        display_box.insert("0.0", f" Loaded {len(rows)} rows.\nPreviewing first 10:\n")
        for r in rows[:10]:
            display_box.insert("end", f"{r}\n")
        display_box.configure(state="disabled")

        # Convert tuples to strings for the BFS
        foods = [", ".join(map(str, row)) for row in rows]
        graph = build_graph_optimized(foods)
        messagebox.showinfo("Success", "Data Ready!")
        
    except Exception as e:
        # This will tell us the EXACT error if it fails again
        import traceback
        error_details = traceback.format_exc()
        print(error_details) # Check your console for this!
        messagebox.showerror("Critical Failure", f"Error: {str(e)}")

def run_search():
    target = entry.get().strip().lower()
    if not target or not foods: return

    start_time = time.perf_counter()
    visited_global = set()
    found_item = None
    
    for start_node in foods:
        if start_node not in visited_global:
            # BFS Search
            queue = deque([start_node])
            while queue:
                current = queue.popleft()
                if target in current.lower():
                    found_item = current
                    break
                if current not in visited_global:
                    visited_global.add(current)
                    for neighbor in graph.get(current, []):
                        if neighbor not in visited_global:
                            queue.append(neighbor)
            if found_item: break

    elapsed = time.perf_counter() - start_time
    
    display_box.configure(state="normal")
    display_box.delete("0.0", "end")
    if found_item:
        display_box.insert("0.0", f"MATCH FOUND:\n{found_item}\n\nTime: {elapsed:.6f}s")
    else:
        display_box.insert("0.0", f"No match found.\nTime: {elapsed:.6f}s")
    display_box.configure(state="disabled")

# UI setup remains the same
entry = ctk.CTkEntry(app, placeholder_text="Search...", width=400)
entry.pack(pady=20)
ctk.CTkButton(app, text="Search ", command=run_search).pack(pady=5)
ctk.CTkButton(app, text="Upload CSV", command=open_file).pack(pady=5)
display_box = ctk.CTkTextbox(app, width=700, height=300)
display_box.pack(pady=20)
display_box.configure(state="disabled")

app.mainloop()
