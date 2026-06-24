import sqlite3
import customtkinter as ctk 
import time
import csv  
from collections import deque
import os
import tkinter as tk 
from tkinter import filedialog, messagebox 
from docling.document_converter import DocumentConverter
app = ctk.CTk()



#------DB-----
conn = sqlite3.connect('search.db')
cursor = conn.cursor()


create_search_table = """
        CREATE TABLE IF NOT EXISTS search(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            content TEXT NOT NULL
        )""" 
cursor.execute(create_search_table)
cursor.commit()








def open_file():
    file_path = filedialog.askopenfilename(
        title="Select File",
        filetypes=[("Documents", "*.pdf *.docx *.pptx *.html *.csv"), ("all files", "*,*")]
    )

    if not file_path:
        return
    
    try:
        
        converter = DocumentConverter()
        result = converter.convert(file_path)

        converted_text = result.document.export_to_markdown()

        

        filename = os.path.basename(file_path)

        cursor.execute("INSERT INTO search (filename, content) VALUES (?,?)", (filename, converted_text))
        cursor.commit()



        

    #display
    

        display_box.configure(state="normal")
        display_box.delete("0.0", "end")

        
        display_box.insert("0.0 f"File '{filename}' processed and indexed.")
        display_box.configure(state="disabled")


        messagebox.showinfo("Success", f"'{filename}' added to the db!")
    
    except Exception as e:
        messagebox.showerror("Error", f"Failed to process file:{str(e)}")


# -------- BUILD GRAPH FROM LIST --------
def build_graph_from_list(foods):
    graph = {}

    for food in foods:
        graph[food] = []

        for other in foods:
            if food != other:
                # connect foods with same first word (method)
                if food.split()[0] == other.split()[0]:
                    graph[food].append(other)

    return graph

# BFS search
def bfs_search(graph, start, target):
    visited = set()
    queue = deque([start])

    target = target.lower().strip()

    while queue:
        current = queue.popleft()

        if target in current.lower(): # Searches for partial matches
            return f"{current} found!"

        if current not in visited: # This section ensures you don't visit the same node
            visited.add(current)

            for neighbour in graph.get(current, []):  # Adds neighbours that are connected to the queue to be explored
                queue.append(neighbour)

    return None

# Load Data
def get_food():
    cursor.execute("SELECT content FROM search ORDER BY id DESC LIMIT 1")
    result = cursor.fetchone()
    
    if result:
        content_string = result[0]
        return content_string.strip().split('\n')
    return []
foods = get_food()
if foods:
    graph = build_graph_from_list(foods)
else:
    print("Database is empty. please open a file first")


# -------- SEARCH FUNCTION --------
def search():
    target = entry.get()

    if not target:
        result_label.configure(text="Please enter a search")
        return

    for start_node in foods:
        result = bfs_search(graph, start_node, target)
        if result:
            result_label.configure(text=result)
            return

    result_label.configure(text="Food not found")


    display_box.configure(state="normal")
    display_box.insert("end", "\nBFS results found!")
    display_box.configure(state="disabled")







# -------- UI --------
entry = ctk.CTkEntry(
    app,
    placeholder_text="Search ...",
    width=350,
    corner_radius=20
)
entry.pack(pady=20)

button = ctk.CTkButton(
    app,
    text="Search",
    command=search,
    corner_radius=20
)
button.pack(pady=10)

result_label = ctk.CTkLabel(app, text="", wraplength=400)
result_label.pack(pady=20)

# press Enter to search
entry.bind("<Return>", lambda event: search())
       










#-------------------------------------------------- GUI -------------------------------------


#      APP TITLE
app.title("BFS SEARCH")
app.geometry("800x400")


ctk.set_default_color_theme("green")
ctk.set_appearance_mode("system")
app.configure(fg_color=("#F2F2F2", "#242424"))



display_box = ctk.CTkTextbox(app,width=500, height=300)
display_box.pack(pady=20)

display_box.insert("0.0", "data saved")
display_box.configure(state="disabled")



#----BUTTONS------------------
open_button = ctk.CTkButton(app, text= "open local file", command= open_file)
open_button.pack(pady=20)


# search_button = ctk.CTkButton(app, text= "open local file", command= )
# search_button_button.pack(pady=20)





app.mainloop()

conn.close)

conn.close