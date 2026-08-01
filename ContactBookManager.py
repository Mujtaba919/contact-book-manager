import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc
import os

curpath = os.path.dirname(__file__)
db_name = "ContactBook.accdb"
db_path = os.path.join(curpath, db_name)
con = pyodbc.connect(fr"DRIVER={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={db_path};")
cursor = con.cursor()

bg = "#1b1d27"
card_bg = "#242736"
txt = "#e9e9f0"
bg2 = "#8b8fa3"
accent = "#7c83fd"
brdr = "#3a3e52"
field_bg = "#0a0b10"
tree_txt = "#c7cbe0"
even = "#2a2e44"
odd = "#20222f"
font = "Arial"

editing_id = None

def set_entry(entry, value):
    entry.delete(0, "end")
    if value:
        entry.insert(0, value)
def clear():
    global editing_id
    name_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    note_entry.delete(0, tk.END)
    address_entry.delete(0, tk.END)
    lblError.config(text="")
    form_title.config(text="Add a New Contact")
    action_hint.config(text="Fill in the details and click Create Contact")
    editing_id = None
def refresh():
    count = len(tree.get_children())
    status.config(text=f"{count} contact{'s' if count != 1 else ''}")
def load(filter_text=""):
    tree.delete(*tree.get_children())
    if filter_text:
        like = f"%{filter_text}%"
        cursor.execute(
            "SELECT ID, [Name], Email, Phone, [Note], Address FROM ContactBook "
            "WHERE [Name] LIKE ? OR Email LIKE ? OR Phone LIKE ?",
            (like, like, like)
        )
    else:
        cursor.execute("SELECT ID, [Name], Email, Phone, [Note], Address FROM ContactBook")

    rows = cursor.fetchall()
    for i, row in enumerate(rows):
        clean = [x if x is not None else "" for x in row]
        tag = "even" if i % 2 == 0 else "odd"
        tree.insert("", "end", values=clean, tags=(tag,))
    refresh()
def add():
    n, e, p, nt, a = (x.get().strip() for x in (name_entry, email_entry, phone_entry, note_entry, address_entry))
    if not n:
        lblError.config(text="Please enter a name before saving")
        return

    cursor.execute(
        "INSERT INTO ContactBook ([Name], Email, Phone, [Note], Address) VALUES (?, ?, ?, ?, ?)",
        (n, e, p, nt, a)
    )
    con.commit()
    clear()
    load(search_var.get())
    status.config(text=f"Added {n} — " + status.cget("text"))
def remove():
    selected = tree.selection()
    lblError.config(text="")
    if not selected:
        lblError.config(text="Select a contact first, then hit remove")
        return

    row = tree.item(selected[0], "values")
    contact_id, contact_name = row[0], row[1]

    confirm = messagebox.askyesno("Remove contact", f"Delete {contact_name} from your contacts?")
    if not confirm:
        return

    cursor.execute("DELETE FROM ContactBook WHERE ID = ?", (contact_id,))
    con.commit()
    clear()
    load(search_var.get())
def open_for_edit(o):
    global editing_id
    selected = tree.selection()
    if not selected:
        return
    row = tree.item(selected[0])["values"]
    lblError.config(text="")

    set_entry(name_entry, row[1])
    set_entry(email_entry, row[2])
    set_entry(phone_entry, row[3])
    set_entry(note_entry, row[4])
    set_entry(address_entry, row[5])

    editing_id = row[0]
    form_title.config(text=f"Editing {str(row[1])[:15]}")
    action_hint.config(text="Update the details below, then click Edit Contact")
def save():
    lblError.config(text="")
    contact_id = editing_id

    if contact_id is None:
        selected = tree.selection()
        if not selected:
            lblError.config(text="Select a contact to edit first")
            return
        contact_id = tree.item(selected[0], "values")[0]

    n, e, p, nt, a = (x.get().strip() for x in (name_entry, email_entry, phone_entry, note_entry, address_entry))
    if not n:
        lblError.config(text="Name can't be empty")
        return

    cursor.execute(
        """UPDATE ContactBook
           SET [Name]=?, Email=?, Phone=?, [Note]=?, Address=?
           WHERE ID=?""",
        (n, e, p, nt, a, contact_id)
    )
    con.commit()
    clear()
    load(search_var.get())
def search(*args):
    load(search_var.get().strip())

root = tk.Tk()
root.title("Contact Book Manager")
root.configure(bg=bg)
root.geometry("1500x750")
root.resizable(False, False)
root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(1, weight=1)

header = tk.Frame(root, bg=bg)
header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
header.grid_columnconfigure(0, weight=1)

tk.Label(header, text="Contact Book", bg=bg, fg=txt, font=(font, 20, "bold")).grid(row=0, column=0, sticky="w")
tk.Label(header, text="Manage your contacts in one place", bg=bg, fg=bg2, font=(font, 10)).grid(row=1, column=0, sticky="w")

search_var = tk.StringVar()
search_var.trace_add("write", search)

search_frame = tk.Frame(header, bg=field_bg, highlightthickness=1, highlightbackground=brdr)
search_frame.grid(row=0, column=1, rowspan=2, sticky="e")

tk.Label(search_frame, text="Search:", bg=field_bg, fg=bg2, font=(font, 9)).pack(side="left", padx=(12, 4), pady=8)
search_entry = tk.Entry(
    search_frame, textvariable=search_var, bg=field_bg, fg=txt, insertbackground=txt,
    relief="flat", font=(font, 10), width=22, bd=0
)
search_entry.pack(side="left", padx=(0, 12), pady=8)

body = tk.Frame(root, bg=bg)
body.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 16))
body.grid_columnconfigure(0, minsize=340)
body.grid_columnconfigure(1, weight=1)
body.grid_rowconfigure(0, weight=1)

card = tk.Frame(body, bg=card_bg, padx=22, pady=20, width=320, height=520)
card.grid(row=0, column=0, sticky="ns", padx=(0, 18))
card.grid_propagate(False)
card.grid_columnconfigure(0, weight=1, uniform="card_cols")
card.grid_columnconfigure(1, weight=1, uniform="card_cols")

form_title = tk.Label(card, text="Add a New Contact", bg=card_bg, fg=txt, font=(font, 13, "bold"), anchor="w")
form_title.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))

action_hint = tk.Label(card, text="Fill in the details and click Create Contact", bg=card_bg, fg=bg2, font=(font, 9), anchor="w")
action_hint.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 16))

tk.Label(card, text="NAME", bg=card_bg, fg=bg2, font=(font, 9, "bold")).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 4))
name_entry = tk.Entry(
    card,
    width=28,
    bg=field_bg,
    fg=txt,
    insertbackground=txt,
    relief="flat",
    highlightthickness=1,
    highlightbackground=brdr,
    highlightcolor=accent,
    font=(font, 10),
    bd=0
)
name_entry.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=5)
name_entry.bind("<FocusIn>", lambda e: name_entry.config(highlightbackground=accent))
name_entry.bind("<FocusOut>", lambda e: name_entry.config(highlightbackground=brdr))

tk.Label(card, text="EMAIL", bg=card_bg, fg=bg2, font=(font, 9, "bold")).grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 4))
email_entry = tk.Entry(
    card,
    width=28,
    bg=field_bg,
    fg=txt,
    insertbackground=txt,
    relief="flat",
    highlightthickness=1,
    highlightbackground=brdr,
    highlightcolor=accent,
    font=(font, 10),
    bd=0
)
email_entry.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=5)
email_entry.bind("<FocusIn>", lambda e: email_entry.config(highlightbackground=accent))
email_entry.bind("<FocusOut>", lambda e: email_entry.config(highlightbackground=brdr))

tk.Label(card, text="PHONE", bg=card_bg, fg=bg2, font=(font, 9, "bold")).grid(row=6, column=0, columnspan=2, sticky="w", pady=(0, 4))
phone_entry = tk.Entry(
    card,
    width=28,
    bg=field_bg,
    fg=txt,
    insertbackground=txt,
    relief="flat",
    highlightthickness=1,
    highlightbackground=brdr,
    highlightcolor=accent,
    font=(font, 10),
    bd=0
)
phone_entry.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=5)
phone_entry.bind("<FocusIn>", lambda e: phone_entry.config(highlightbackground=accent))
phone_entry.bind("<FocusOut>", lambda e: phone_entry.config(highlightbackground=brdr))

tk.Label(card, text="NOTE", bg=card_bg, fg=bg2, font=(font, 9, "bold")).grid(row=8, column=0, columnspan=2, sticky="w", pady=(0, 4))
note_entry = tk.Entry(
    card,
    width=28,
    bg=field_bg,
    fg=txt,
    insertbackground=txt,
    relief="flat",
    highlightthickness=1,
    highlightbackground=brdr,
    highlightcolor=accent,
    font=(font, 10),
    bd=0
)
note_entry.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=5)
note_entry.bind("<FocusIn>", lambda e: note_entry.config(highlightbackground=accent))
note_entry.bind("<FocusOut>", lambda e: note_entry.config(highlightbackground=brdr))

tk.Label(card, text="ADDRESS", bg=card_bg, fg=bg2, font=(font, 9, "bold")).grid(row=10, column=0, columnspan=2, sticky="w", pady=(0, 4))
address_entry = tk.Entry(
    card,
    width=28,
    bg=field_bg,
    fg=txt,
    insertbackground=txt,
    relief="flat",
    highlightthickness=1,
    highlightbackground=brdr,
    highlightcolor=accent,
    font=(font, 10),
    bd=0
)
address_entry.grid(row=11, column=0, columnspan=2, sticky="ew", pady=(0, 12), ipady=5)
address_entry.bind("<FocusIn>", lambda e: address_entry.config(highlightbackground=accent))
address_entry.bind("<FocusOut>", lambda e: address_entry.config(highlightbackground=brdr))

card.grid_rowconfigure(17, weight=1)

lblError = tk.Label(card, text="", bg=card_bg, fg="#e0556f", font=(font, 9, "bold"), anchor="w")
lblError.grid(row=12, column=0, columnspan=2, sticky="ew", pady=(2, 12))

create_btn = tk.Button(card, text="Create Contact", command=add,
                        bg=brdr, fg="#ffffff", activebackground=bg2, activeforeground="#ffffff",
                        relief="flat", bd=0, font=(font, 10, "bold"), width=14, height=2, cursor="hand2")
create_btn.bind("<Enter>", lambda e: create_btn.config(bg=bg2))
create_btn.bind("<Leave>", lambda e: create_btn.config(bg=brdr))
create_btn.grid(row=13, column=0, sticky="ew", padx=(0, 6), pady=(0, 8))

edit_btn = tk.Button(card, text="Edit Contact", command=save,
                      bg=brdr, fg="#ffffff", activebackground=bg2, activeforeground="#ffffff",
                      relief="flat", bd=0, font=(font, 10, "bold"), width=14, height=2, cursor="hand2")
edit_btn.bind("<Enter>", lambda e: edit_btn.config(bg=bg2))
edit_btn.bind("<Leave>", lambda e: edit_btn.config(bg=brdr))
edit_btn.grid(row=13, column=1, sticky="ew", padx=(6, 0), pady=(0, 8))

remove_btn = tk.Button(card, text="Remove Contact", command=remove,
                        bg=brdr, fg="#ffffff", activebackground=bg2, activeforeground="#ffffff",
                        relief="flat", bd=0, font=(font, 10, "bold"), width=14, height=2, cursor="hand2")
remove_btn.bind("<Enter>", lambda e: remove_btn.config(bg=bg2))
remove_btn.bind("<Leave>", lambda e: remove_btn.config(bg=brdr))
remove_btn.grid(row=14, column=0, sticky="ew", padx=(0, 6))

clear_btn = tk.Button(card, text="Clear Contact", command=clear,
                       bg=brdr, fg="#ffffff", activebackground=bg2, activeforeground="#ffffff",
                       relief="flat", bd=0, font=(font, 10, "bold"), width=14, height=2, cursor="hand2")
clear_btn.bind("<Enter>", lambda e: clear_btn.config(bg=bg2))
clear_btn.bind("<Leave>", lambda e: clear_btn.config(bg=brdr))
clear_btn.grid(row=14, column=1, sticky="ew", padx=(6, 0))

table_card = tk.Frame(body, bg=card_bg, bd=0, highlightthickness=0)
table_card.grid(row=0, column=1, sticky="nsew")
table_card.grid_columnconfigure(0, weight=1)
table_card.grid_rowconfigure(0, weight=1)

ttk_style = ttk.Style()
ttk_style.theme_use("clam")
ttk_style.configure("Treeview", background=even, foreground=txt, fieldbackground=even, borderwidth=0, rowheight=30, font=(font, 10))
ttk_style.configure("Treeview.Heading", background=card_bg, foreground=tree_txt, relief="flat", font=(font, 9, "bold"))
ttk_style.map("Treeview", background=[("selected", accent)], foreground=[("selected", "#ffffff")])
ttk_style.map("Treeview.Heading", background=[("active", card_bg)])
ttk_style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

tree = ttk.Treeview(
    table_card, columns=("ID", "Name", "Email", "Phone", "Note", "Address"),
    show="headings", displaycolumns=("Name", "Email", "Phone", "Note", "Address")
)
tree.tag_configure("even", background=even)
tree.tag_configure("odd", background=odd)

tree.column("ID", width=0, stretch=False)
tree.column("Name", width=170, anchor="w")
tree.column("Email", width=200, anchor="w")
tree.column("Phone", width=130, anchor="w")
tree.column("Note", width=150, anchor="w")
tree.column("Address", width=150, anchor="w")

for c in ("Name", "Email", "Phone", "Note", "Address"):
    tree.heading(c, text=c.upper())

tree.grid(row=0, column=0, sticky="nsew", padx=16, pady=(0, 16))
tree.bind("<Double-1>", open_for_edit)

footer = tk.Frame(root, bg=bg)
footer.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 18))
status = tk.Label(footer, text="0 contacts", bg=bg, fg=bg2, font=(font, 9))
status.pack(side="left")

load()
root.mainloop()