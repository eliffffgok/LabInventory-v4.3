"""
LabInventory v4.3 - Visual Laboratory Inventory & Supply Management System
---------------------------------------------------------------------------
Author: Elif Gök
Purpose: Digitalizes wet-lab reagent tracking by replacing static spreadsheets 
         with a color-coded visual shelf interface, automated expiry/stock 
         monitoring, and persistent JSON storage.
Dependencies: Python 3.x Standard Library only (tkinter, json, os, datetime).
"""

import json
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox

# Pre-defined Chemical Library: Maps reagent names to (Unit, Critical_Threshold, Storage_Location)
# Used to auto-fill registration forms and prevent manual data-entry typos.
LIB = {
    "Ethanol 70%": ("mL", 200, "Flammable"),
    "Acetone": ("mL", 150, "Flammable"),
    "Methanol": ("mL", 200, "Flammable"),
    "LB Broth": ("g", 100, "Room Temp"),
    "Agarose": ("g", 50, "Room Temp"),
    "NaCl": ("g", 250, "Room Temp"),
    "PBS Buffer": ("mL", 250, "+4°C Fridge"),
    "BSA": ("g", 20, "+4°C Fridge"),
    "Taq Polymerase": ("µL", 50, "-20°C Freezer"),
    "Trypsin-EDTA": ("mL", 30, "-20°C Freezer")
}


class CompactLabApp:
    def __init__(self, root):
        """Initializes the main application window, loads JSON data, and triggers initial stock audit."""
        self.root = root
        self.root.title("LabInventory v4.3 - Stable Compact Edition")
        self.root.geometry("1000x650")
        self.root.configure(bg="#FFF8DC")  # Warm cream background for high visual contrast
        
        self.db_file = "lab_data.json"
        self.db = {"inv": [], "shop": []}  # Unified schema holding inventory & shopping list
        self.io()
        
        # Populates demo shelves on first launch if no existing database file is found
        if not self.db["inv"]:
            self.load_sample_data()
            
        self.gui()
        self.check()  # Audits stock/expiry and renders shelves immediately upon startup

    def load_sample_data(self):
        """Generates sample chemical entries demonstrating all 5 status colors on first run."""
        today = datetime.now().date()
        self.db["inv"] = [
            {"name": "Ethanol 70%", "qty": 850, "unit": "mL", "cond": "Flammable", "exp": (today + timedelta(days=180)).strftime("%d/%m/%Y"), "crit": 200},
            {"name": "Acetone", "qty": 120, "unit": "mL", "cond": "Flammable", "exp": (today + timedelta(days=120)).strftime("%d/%m/%Y"), "crit": 150},
            {"name": "Methanol", "qty": 500, "unit": "mL", "cond": "Flammable", "exp": (today + timedelta(days=15)).strftime("%d/%m/%Y"), "crit": 200},
            {"name": "LB Broth", "qty": 400, "unit": "g", "cond": "Room Temp", "exp": (today + timedelta(days=240)).strftime("%d/%m/%Y"), "crit": 100},
            {"name": "Agarose", "qty": 55, "unit": "g", "cond": "Room Temp", "exp": (today + timedelta(days=90)).strftime("%d/%m/%Y"), "crit": 50},
            {"name": "NaCl", "qty": 1000, "unit": "g", "cond": "Room Temp", "exp": (today - timedelta(days=5)).strftime("%d/%m/%Y"), "crit": 250},
            {"name": "PBS Buffer", "qty": 600, "unit": "mL", "cond": "+4°C Fridge", "exp": (today + timedelta(days=60)).strftime("%d/%m/%Y"), "crit": 250},
            {"name": "Taq Polymerase", "qty": 40, "unit": "µL", "cond": "-20°C Freezer", "exp": (today + timedelta(days=10)).strftime("%d/%m/%Y"), "crit": 50}
        ]

    def io(self, save=False):
        """Handles local JSON persistence so inventory records survive app restarts without an external DB."""
        if save:
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump(self.db, f, indent=4, ensure_ascii=False)
        else:
            if os.path.exists(self.db_file):
                with open(self.db_file, "r", encoding="utf-8") as f:
                    self.db = json.load(f)

    def gui(self):
        """Builds the top navigation bar, live search filter, and scrollable shelf canvas."""
        top = tk.Frame(self.root, bg="#2c3e50", pady=10, padx=15)
        top.pack(fill="x")
        
        tk.Label(top, text="🧪 LabInventory v4.3", fg="white", bg="#2c3e50", font=("Arial", 14, "bold")).pack(side="left")
        
        # Live search bar bound to StringVar to filter bottles dynamically as the user types
        self.src = tk.StringVar()
        self.src.trace("w", lambda *a: self.draw())
        tk.Entry(top, textvariable=self.src, width=25, font=("Arial", 10)).pack(side="left", padx=20)
        
        # Primary action buttons
        tk.Button(top, text="🛒 Shopping List", command=self.shop_modal, bg="#e67e22", fg="white", font=("Arial", 9, "bold"), cursor="hand2").pack(side="right", padx=5)
        tk.Button(top, text="+ New Bottle", command=self.add_modal, bg="#27ae60", fg="white", font=("Arial", 9, "bold"), cursor="hand2").pack(side="right", padx=5)

        # Scrollable canvas architecture to support large inventories without clipping
        canvas = tk.Canvas(self.root, bg="#FFF8DC", highlightthickness=0)
        sb = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        self.area = tk.Frame(canvas, bg="#FFF8DC")
        
        self.area.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.area, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def check(self):
        """
        Automated Background Auditor:
        Scans all bottles for low stock (qty <= crit) OR upcoming expiration (<= 30 days).
        Automatically appends flagged items to the shopping list without duplicates, saves to JSON, and refreshes UI.
        """
        shop_names = [x["name"] for x in self.db["shop"]]
        for u in self.db["inv"]:
            days = (datetime.strptime(u["exp"], "%d/%m/%Y").date() - datetime.now().date()).days
            if (u["qty"] <= u["crit"] or days <= 30) and u["name"] not in shop_names:
                reason = "⚠️ Auto Expiry" if days <= 30 else "⚠️ Auto Crit"
                self.db["shop"].append({"name": u["name"], "type": reason, "status": "Order"})
                shop_names.append(u["name"])
        
        self.io(save=True)
        self.draw()

    def draw(self):
        """
        Dynamic Visual Shelf Renderer:
        Groups reagents by storage location and renders each bottle as a color-coded interactive button:
        - Orange (#e67e22): Expired (< 0 days)
        - Yellow (#f1c40f): Expiring soon (<= 30 days)
        - Red    (#e74c3c): Critical/Empty stock (qty <= crit)
        - Purple (#9B59B6): Approaching critical threshold (qty <= 1.2 * crit)
        - Teal   (#1abc9c): Healthy stock & valid date
        """
        for w in self.area.winfo_children():
            w.destroy()
            
        q = self.src.get().lower()
        cabs = {}
        for u in self.db["inv"]:
            if q in u["name"].lower() or q in u["cond"].lower():
                cabs.setdefault(u["cond"], []).append(u)
        
        for c_name, bottles in cabs.items():
            rf = tk.LabelFrame(self.area, text=f" 🗄️ {c_name} ", font=("Arial", 10, "bold"), bg="#FFF8DC", fg="#2c3e50")
            rf.pack(fill="x", padx=15, pady=10)
            
            for i, b in enumerate(bottles):
                days = (datetime.strptime(b["exp"], "%d/%m/%Y").date() - datetime.now().date()).days
                clr = (
                    "#e67e22" if days < 0 else
                    "#f1c40f" if days <= 30 else
                    "#e74c3c" if b["qty"] <= b["crit"] else
                    "#9B59B6" if b["qty"] <= b["crit"] * 1.2 else
                    "#1abc9c"
                )
                txt = f"🛢️\n{b['name']}\n{b['qty']} {b['unit']}\n{'⚠️ EXP' if days <= 30 else '✓ OK'}"
                # Grid layout arranges bottles in clean 7-column rows using integer division & modulo
                tk.Button(
                    rf, text=txt, bg=clr, fg="white", font=("Arial", 8, "bold"),
                    width=11, height=4, cursor="hand2",
                    command=lambda item=b: self.use(item)
                ).grid(row=i // 7, column=i % 7, padx=8, pady=8)

    def use(self, b):
        """Interactive consumption dialog: Deducts used reagent volume or deletes empty bottle via '-1' shortcut."""
        days = (datetime.strptime(b["exp"], "%d/%m/%Y").date() - datetime.now().date()).days
        p = f"🧪 {b['name']}\nExp: {b['exp']} ({days} days left)\nStock: {b['qty']} / {b['crit']} {b['unit']}\n\nAmount used (Enter -1 to DELETE bottle):"
        res = simpledialog.askfloat("Action", p, minvalue=-1.0, maxvalue=b["qty"])
        if res is not None:
            if res == -1:
                self.db["inv"].remove(b)
            else:
                b["qty"] = round(b["qty"] - res, 2)
            self.check()

    def add_modal(self):
        """Modal registration window featuring event-driven auto-fill from the chemical library."""
        w = tk.Toplevel(self.root)
        w.title("New Bottle")
        w.geometry("280x400")
        w.configure(padx=20, bg="white")
        es = {}
        
        exp_entry = ttk.Entry(w)
        exp_entry.insert(0, "31/12/2026")
        
        fields = [
            ("Name", ttk.Combobox(w, values=list(LIB.keys()))),
            ("Qty", ttk.Entry(w)),
            ("Unit", ttk.Entry(w)),
            ("Loc", ttk.Combobox(w, values=["Room Temp", "+4°C Fridge", "-20°C Freezer", "Flammable"])),
            ("Exp", exp_entry),
            ("Crit", ttk.Entry(w))
        ]
        for n, obj in fields:
            tk.Label(w, text=n + ":", bg="white", font=("Arial", 8, "bold")).pack(anchor="w")
            obj.pack(fill="x", pady=2)
            es[n] = obj
        
        def fill(e):
            """Event listener: Auto-populates unit, critical limit, and cabinet location on chemical selection."""
            if es["Name"].get() in LIB:
                u, c, l = LIB[es["Name"].get()]
                for k, v in [("Unit", u), ("Crit", str(c))]:
                    es[k].delete(0, "end")
                    es[k].insert(0, v)
                es["Loc"].set(l)
                
        es["Name"].bind("<<ComboboxSelected>>", fill)

        def save():
            """Validates numeric & date formats before committing the new bottle to JSON."""
            try:
                datetime.strptime(es["Exp"].get(), "%d/%m/%Y")
                self.db["inv"].append({
                    "name": es["Name"].get(),
                    "qty": float(es["Qty"].get()),
                    "unit": es["Unit"].get(),
                    "cond": es["Loc"].get() or "Room Temp",
                    "exp": es["Exp"].get(),
                    "crit": float(es["Crit"].get())
                })
                w.destroy()
                self.check()
            except Exception:
                messagebox.showerror("Err", "Check inputs! (Date: DD/MM/YYYY)")
                
        tk.Button(w, text="Add Bottle", command=save, bg="#27ae60", fg="white", font=("Arial", 10, "bold")).pack(fill="x", pady=10)

    def shop_modal(self):
        """Hybrid procurement manager combining system-flagged shortages with manual lab supply requests."""
        w = tk.Toplevel(self.root)
        w.title("Shopping List")
        w.geometry("450x400")
        
        f = tk.Frame(w)
        f.pack(fill="x", pady=5)
        e = ttk.Entry(f)
        e.pack(side="left", expand=True, fill="x", padx=5)
        
        def add():
            if e.get():
                self.db["shop"].append({"name": e.get(), "type": "📦 Manual", "status": "Order"})
                e.delete(0, "end")
                ref()
                
        tk.Button(f, text="Add", command=add, bg="#27ae60", fg="white").pack(side="left", padx=5)
        
        t = ttk.Treeview(w, columns=("n", "t", "s"), show="headings")
        for c, h in zip(("n", "t", "s"), ("Item", "Type", "Status")):
            t.heading(c, text=h)
            t.column(c, width=100)
        t.pack(fill="both", expand=True)
        
        def ref():
            """Synchronizes the Treeview table with JSON storage."""
            for i in t.get_children():
                t.delete(i)
            for x in self.db["shop"]:
                t.insert("", "end", values=(x["name"], x["type"], x["status"]))
            self.io(save=True)
            
        ref()
        
        def rm():
            if t.selection():
                del self.db["shop"][t.index(t.selection()[0])]
                ref()
                
        tk.Button(w, text="✔ Received", command=rm, bg="#e74c3c", fg="white", font=("Arial", 10, "bold")).pack(fill="x", pady=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = CompactLabApp(root)
    root.mainloop()