from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from users_data import create_table, DB_NAME, save_application as db_save_application
import sqlite3

class ApplicationTracker:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1000x1000")
        self.root.title("Application Tracker!")
        self.root.configure(bg = "yellow")
        self.applications = []
        self.jobTitle = StringVar()
        self.companyName = StringVar()
        self.dateApplied = StringVar()
        self.status = StringVar()
        self.id_delete = StringVar()
        self.createFrame()
        self.addWidgets()

        self.row_to_id = {}  # map displayed row numbers to actual DB ids

    def save_application(self, event=None):
        job = self.jobTitle.get().strip()
        company = self.companyName.get().strip()
        date = self.dateApplied.get().strip()
        status = self.status.get().strip()

        if not job or not company or not date or not status:
            messagebox.showerror("Missing Fields", "Please fill in all fields before saving!")
            return

        app_data = {
            "jobTitle": self.jobTitle.get(),
            "companyName": self.companyName.get(),
            "dateApplied": self.dateApplied.get(),
            "status": self.status.get()
        }

        self.applications.append(app_data)
        db_save_application(app_data)
        self.jobTitle.set("")
        self.companyName.set("")
        self.dateApplied.set("")
        self.status.set("")
        

    def createFrame(self):
        self.mainFrame = Frame(self.root, padx=12, pady=12)
        self.mainFrame.grid(column=0, row=0, sticky=(N, W, E, S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.configure(bg = "blue")
        for i in range(3):
            self.mainFrame.columnconfigure(i, weight=1)
            self.mainFrame.rowconfigure(i, weight=1)

    def addWidgets(self):
       
        greeting_label = ttk.Label(self.mainFrame, text="Welcome to Application Tracker!", font=("gray", 20, "bold italic"))
        greeting_label.grid(column=0, row=0, columnspan=3, sticky=N, padx=10, pady=10)

        # Small frame to hold buttons in a row
        button_frame = ttk.Frame(self.mainFrame)
        button_frame.grid(column=0, row=1, columnspan=3, pady=20)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Small.TButton", font=("Helvetica", 12, "bold"), padding=(8,8), foreground="white", background="blue")
        style.map("Small.TButton",
              background=[("active", "black")],
              foreground=[("active", "green")])

        # Buttons inside the frame
        ttk.Button(button_frame, text="Enter Application", style="Small.TButton", command=self.addApplication).grid(column=0, row=0, padx=5)
        ttk.Button(button_frame, text="View Applications", style="Small.TButton", command=self.showApplicationWindow).grid(column=1, row=0, padx=5)


    def addApplication(self):
        win = Toplevel(self.root)
        win.title("Add New Application")
        win.geometry("400x300")
        label_style = ttk.Style()
        label_style.configure("FormLabel.TLabel", font=("Helvetica", 15, "bold"), foreground="grey")
        entry_style = ttk.Style()
        entry_style.configure("EntryBox.TEntry", font=("Times New Roman", 40))

        ttk.Label(win, text="Job Title", style="FormLabel.TLabel").grid(column=0, row=0, sticky=W, padx=10, pady=5)
        jobTitleEntry = ttk.Entry(win, textvariable=self.jobTitle, style="EntryBox.TEntry")
        jobTitleEntry.grid(column=1, row=0, sticky=(W,E), padx=10, pady=5)

        ttk.Label(win, text="Company Name", style="FormLabel.TLabel").grid(column=0, row=1, sticky=W, padx=10, pady=5)
        companyEntry = ttk.Entry(win, textvariable=self.companyName, style="EntryBox.TEntry")
        companyEntry.grid(column=1, row=1, sticky=(W,E), padx=10, pady=5)

        ttk.Label(win, text="Date Applied", style="FormLabel.TLabel").grid(column=0, row=2, sticky=W, padx=10, pady=5)
        dateEntry = ttk.Entry(win, textvariable=self.dateApplied, style="EntryBox.TEntry")
        dateEntry.grid(column=1, row=2, sticky=(W,E), padx=10, pady=5)

        ttk.Label(win, text="Status", style="FormLabel.TLabel").grid(column=0, row=3, sticky=W, padx=10, pady=5)
        statusOptions = ["Applied", "Interviewing", "Accepted", "Denied"]
        statusComboBox = ttk.Combobox(win, textvariable=self.status, values=statusOptions, state="readonly")
        statusComboBox.grid(column=1, row=3, sticky=(W,E), padx=10, pady=5)

    # Save button
        saveButton = ttk.Button(win, text="Save Application", command=lambda: [self.save_application(), win.destroy()])
        saveButton.grid(column=0, row=4, columnspan=2, pady=15)

    # Make columns expand nicely
        win.columnconfigure(0, weight=1)
        win.columnconfigure(1, weight=2)
        




    def showApplicationWindow(self):
        win = Toplevel()
        win.title("All Applications")
        win.geometry("700x400")

        columns = ("id", "companyName", "jobTitle", "dateApplied", "status")
        tree = ttk.Treeview(win, columns=columns, show="headings")
        tree.heading("id", text="Row #")
        tree.heading("companyName", text="Company")
        tree.heading("jobTitle", text="Position")
        tree.heading("dateApplied", text="Date Applied")
        tree.heading("status", text="Status")

        # Column widths
        tree.column("id", width=50)
        tree.column("companyName", width=150)
        tree.column("jobTitle", width=150)
        tree.column("dateApplied", width=100)
        tree.column("status", width=100)
        tree.pack(fill=BOTH, expand=True)

        # Fetch rows from DB
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, company, position, date_applied, status FROM applications")
        rows = cursor.fetchall()
        conn.close()

        # Reset row-to-id mapping
        self.row_to_id.clear()
        for i, row in enumerate(rows, start=1):
            tree.insert("", END, values=(i, row[1], row[2], row[3], row[4]))
            self.row_to_id[i] = row[0]

        def delete_selected():
            selected_item = tree.selection()
            if not selected_item:
                messagebox.showerror("Error", "Please select a row to delete")
                return
            item = selected_item[0]
            row_number = int(tree.item(item, "values")[0])
            db_id = self.row_to_id[row_number]

            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM applications WHERE id = ?", (db_id,))
            tree.delete(item)
            messagebox.showinfo("Deleted", f"Row#{row_number} deleted!")
        
        tree.pack(fill=BOTH, expand=True, padx=10, pady=10)  # pack the Treeview
        delete_button = ttk.Button(win, text="Delete Selected", command=delete_selected)
        delete_button.pack(pady=10)


if __name__ == "__main__":
    create_table()
    root = Tk()
    app = ApplicationTracker(root)
    root.mainloop()




