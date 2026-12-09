"""IT Help Desk Ticket Management System - Python desktop application."""
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

import database


class HelpDeskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IT Help Desk Ticket Management System")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.user = None
        self.style = ttk.Style()
        self.style.configure("Treeview", rowheight=27)
        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=35)
        frame.place(relx=.5, rely=.48, anchor="center")
        ttk.Label(frame, text="IT HELP DESK", font=("Segoe UI", 22, "bold")).pack(pady=(0, 5))
        ttk.Label(frame, text="Sign in to manage support tickets").pack(pady=(0, 20))
        ttk.Label(frame, text="Username").pack(anchor="w")
        username = ttk.Entry(frame, width=34)
        username.pack(pady=(3, 12))
        ttk.Label(frame, text="Password").pack(anchor="w")
        password = ttk.Entry(frame, width=34, show="•")
        password.pack(pady=(3, 15))

        def login(event=None):
            account = database.authenticate(username.get(), password.get())
            if not account:
                messagebox.showerror("Login failed", "Invalid username or password.")
                return
            self.user = account
            self.show_dashboard()

        ttk.Button(frame, text="Login", command=login).pack(fill="x", pady=4)
        ttk.Button(frame, text="Create employee account",
                   command=self.show_register).pack(fill="x", pady=4)
        ttk.Label(frame, text="Demo admin: admin  |  Password: Admin@12345",
                  foreground="#666").pack(pady=(15, 0))
        password.bind("<Return>", login)
        username.focus()

    def show_register(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=35)
        frame.place(relx=.5, rely=.5, anchor="center")
        ttk.Label(frame, text="Employee Registration",
                  font=("Segoe UI", 19, "bold")).pack(pady=(0, 18))
        fields = {}
        for label in ("Full name", "Username", "Password", "Confirm password"):
            ttk.Label(frame, text=label).pack(anchor="w")
            entry = ttk.Entry(frame, width=36,
                              show="•" if "Password" in label else "")
            entry.pack(pady=(3, 10))
            fields[label] = entry

        def register():
            name = fields["Full name"].get().strip()
            username = fields["Username"].get().strip()
            password = fields["Password"].get()
            confirm = fields["Confirm password"].get()
            if not all((name, username, password, confirm)):
                messagebox.showwarning("Required", "Please complete every field.")
                return
            if len(password) < 8:
                messagebox.showwarning("Password", "Use at least 8 characters.")
                return
            if password != confirm:
                messagebox.showerror("Password", "Passwords do not match.")
                return
            try:
                database.register_user(username, name, password)
                messagebox.showinfo("Success", "Account created. Please log in.")
                self.show_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("Username", "That username is already taken.")

        ttk.Button(frame, text="Register", command=register).pack(fill="x", pady=4)
        ttk.Button(frame, text="Back to login", command=self.show_login).pack(fill="x")

    def show_dashboard(self):
        self.clear()
        header = ttk.Frame(self.root, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="IT Help Desk",
                  font=("Segoe UI", 20, "bold")).pack(side="left")
        ttk.Label(header, text=f"Signed in: {self.user['full_name']} ({self.user['role']})"
                  ).pack(side="left", padx=22)
        ttk.Button(header, text="Logout", command=self.logout).pack(side="right")

        stats = ttk.Frame(self.root, padding=(18, 4))
        stats.pack(fill="x")
        self.stat_labels = {}
        for status in ("Open", "In Progress", "Resolved", "Closed"):
            card = ttk.LabelFrame(stats, text=status, padding=12)
            card.pack(side="left", fill="x", expand=True, padx=5)
            label = ttk.Label(card, text="0", font=("Segoe UI", 19, "bold"))
            label.pack()
            self.stat_labels[status] = label

        actions = ttk.Frame(self.root, padding=(18, 12))
        actions.pack(fill="x")
        if self.user["role"] == "employee":
            ttk.Button(actions, text="＋ Create ticket",
                       command=self.create_ticket_window).pack(side="left")
        else:
            ttk.Label(actions, text="Administrator view: manage all employee tickets"
                      ).pack(side="left")
        ttk.Label(actions, text="Search").pack(side="left", padx=(25, 5))
        self.search_var = tk.StringVar()
        search = ttk.Entry(actions, textvariable=self.search_var, width=28)
        search.pack(side="left")
        search.bind("<KeyRelease>", lambda _event: self.refresh_tickets())
        ttk.Button(actions, text="Refresh", command=self.refresh_tickets).pack(side="right")

        columns = ("id", "title", "requester", "category", "priority",
                   "status", "assigned", "created")
        self.table = ttk.Treeview(self.root, columns=columns, show="headings",
                                  selectmode="browse")
        headings = {"id": "ID", "title": "Issue", "requester": "Requested by",
                    "category": "Category", "priority": "Priority", "status": "Status",
                    "assigned": "Assigned to", "created": "Created"}
        widths = {"id": 55, "title": 230, "requester": 145, "category": 115,
                  "priority": 85, "status": 105, "assigned": 120, "created": 145}
        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="w")
        self.table.pack(fill="both", expand=True, padx=18, pady=(0, 8))
        self.table.bind("<Double-1>", lambda _event: self.open_selected_ticket())

        footer = ttk.Frame(self.root, padding=(18, 5, 18, 15))
        footer.pack(fill="x")
        ttk.Button(footer, text="View / Update selected",
                   command=self.open_selected_ticket).pack(side="left")
        if self.user["role"] == "admin":
            ttk.Button(footer, text="Delete selected",
                       command=self.remove_selected_ticket).pack(side="left", padx=8)
        self.refresh_tickets()

    def logout(self):
        self.user = None
        self.show_login()

    def refresh_tickets(self):
        if not hasattr(self, "table") or not self.table.winfo_exists():
            return
        for item in self.table.get_children():
            self.table.delete(item)
        query = self.search_var.get().lower().strip()
        for ticket in database.list_tickets(self.user):
            searchable = " ".join(str(ticket[k] or "") for k in
                                  ("id", "title", "requester", "category",
                                   "priority", "status", "assigned_to")).lower()
            if query and query not in searchable:
                continue
            self.table.insert("", "end", values=(
                ticket["id"], ticket["title"], ticket["requester"],
                ticket["category"], ticket["priority"], ticket["status"],
                ticket["assigned_to"], ticket["created_at"]
            ))
        counts = database.ticket_counts(self.user)
        for status, label in self.stat_labels.items():
            label.config(text=str(counts[status]))

    def selected_id(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select ticket", "Please select a ticket first.")
            return None
        return int(self.table.item(selected[0], "values")[0])

    def create_ticket_window(self):
        win = tk.Toplevel(self.root)
        win.title("Create support ticket")
        win.geometry("470x490")
        win.transient(self.root)
        frame = ttk.Frame(win, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Create Support Ticket",
                  font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(0, 15))
        ttk.Label(frame, text="Issue title").pack(anchor="w")
        title = ttk.Entry(frame)
        title.pack(fill="x", pady=(3, 10))
        ttk.Label(frame, text="Description").pack(anchor="w")
        description = tk.Text(frame, height=6, wrap="word")
        description.pack(fill="x", pady=(3, 10))
        ttk.Label(frame, text="Category").pack(anchor="w")
        category = ttk.Combobox(frame, state="readonly",
                                values=("Hardware", "Software", "Network",
                                        "Account / Login", "Other"))
        category.set("Software")
        category.pack(fill="x", pady=(3, 10))
        ttk.Label(frame, text="Priority").pack(anchor="w")
        priority = ttk.Combobox(frame, state="readonly",
                                values=("Low", "Medium", "High"))
        priority.set("Medium")
        priority.pack(fill="x", pady=(3, 15))

        def save():
            if not title.get().strip() or not description.get("1.0", "end").strip():
                messagebox.showwarning("Required", "Enter a title and description.")
                return
            database.create_ticket(title.get(), description.get("1.0", "end"),
                                   category.get(), priority.get(), self.user["id"])
            messagebox.showinfo("Created", "Your support ticket has been created.")
            win.destroy()
            self.refresh_tickets()

        ttk.Button(frame, text="Submit ticket", command=save).pack(fill="x")

    def open_selected_ticket(self):
        ticket_id = self.selected_id()
        if ticket_id is None:
            return
        ticket = next((t for t in database.list_tickets(self.user)
                       if t["id"] == ticket_id), None)
        if not ticket:
            return
        win = tk.Toplevel(self.root)
        win.title(f"Ticket #{ticket_id}")
        win.geometry("520x590")
        frame = ttk.Frame(win, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=f"Ticket #{ticket_id}: {ticket['title']}",
                  font=("Segoe UI", 16, "bold"), wraplength=460).pack(anchor="w")
        ttk.Label(frame, text=f"Requested by: {ticket['requester']}").pack(anchor="w", pady=5)
        ttk.Label(frame, text="Description").pack(anchor="w", pady=(12, 3))
        desc = tk.Text(frame, height=5, wrap="word")
        desc.insert("1.0", ticket["description"])
        desc.config(state="disabled")
        desc.pack(fill="x")
        ttk.Label(frame, text="Status").pack(anchor="w", pady=(12, 3))
        status = ttk.Combobox(frame, state="readonly",
                              values=("Open", "In Progress", "Resolved", "Closed"))
        status.set(ticket["status"])
        status.pack(fill="x")
        ttk.Label(frame, text="Priority").pack(anchor="w", pady=(10, 3))
        priority = ttk.Combobox(frame, state="readonly", values=("Low", "Medium", "High"))
        priority.set(ticket["priority"])
        priority.pack(fill="x")
        ttk.Label(frame, text="Assigned to (IT staff)").pack(anchor="w", pady=(10, 3))
        assigned = ttk.Entry(frame)
        assigned.insert(0, ticket["assigned_to"] or "")
        assigned.pack(fill="x")
        ttk.Label(frame, text="Resolution notes").pack(anchor="w", pady=(10, 3))
        resolution = tk.Text(frame, height=4, wrap="word")
        resolution.insert("1.0", ticket["resolution"] or "")
        resolution.pack(fill="x")

        def save():
            if self.user["role"] != "admin":
                messagebox.showinfo("View only", "Only administrators can update tickets.")
                return
            database.update_ticket(ticket_id, status.get(), priority.get(),
                                   assigned.get(), resolution.get("1.0", "end"))
            win.destroy()
            self.refresh_tickets()
            messagebox.showinfo("Updated", "Ticket details have been updated.")

        if self.user["role"] == "admin":
            ttk.Button(frame, text="Save changes", command=save).pack(fill="x", pady=14)
        else:
            ttk.Label(frame, text="Employees can view their tickets; admins manage updates.",
                      foreground="#666").pack(pady=12)

    def remove_selected_ticket(self):
        ticket_id = self.selected_id()
        if ticket_id is None:
            return
        if messagebox.askyesno("Confirm delete",
                               f"Delete ticket #{ticket_id}? This cannot be undone."):
            database.delete_ticket(ticket_id)
            self.refresh_tickets()


if __name__ == "__main__":
    database.initialize_database()
    root = tk.Tk()
    HelpDeskApp(root)
    root.mainloop()
