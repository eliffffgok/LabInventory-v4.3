# 🧪 LabInventory v4.3 - Visual Laboratory Inventory & Supply Management System

**LabInventory v4.3** is a lightweight desktop application designed to digitalize wet-lab reagent and chemical tracking. Instead of static spreadsheets, it provides a color-coded visual shelf interface, automated expiration and low-stock monitoring, and a self-updating procurement list backed by local JSON persistence.

---
## ✨ Key Features

* **🎨 Dynamic Color-Coded Shelves:** Categorizes chemicals by storage environment (`Flammable`, `Room Temp`, `+4°C Fridge`, `-20°C Freezer`) and dynamically assigns status colors:
  * **Orange:** Expired (`< 0 days`)
  * **Yellow:** Expiring soon (`≤ 30 days`)
  * **Red:** Critical or empty stock (`qty ≤ critical threshold`)
  * **Purple:** Approaching critical limit (`qty ≤ 1.2 × critical threshold`)
  * **Teal:** Healthy stock & valid expiration date
* **⚡ Smart Chemical Library Auto-Fill:** Selecting a reagent from the built-in library automatically populates its measurement unit, critical threshold, and storage condition to prevent manual entry errors.
* **🖱️ One-Click Consumption & Deletion:** Clicking any bottle opens a quick dialog to log reagent usage or delete empty containers instantly using the `-1` shortcut.
* **🛒 Automated Hybrid Shopping List:** Continuously audits inventory in the background and automatically flags low-stock (`⚠️ Auto Crit`) or near-expiry (`⚠️ Auto Expiry`) items alongside manual lab supply entries (`📦 Manual`).
* **💾 Zero-Setup Persistence:** Built exclusively with Python's standard library (`tkinter`, `json`, `os`, `datetime`)—no external database or third-party packages required.

---
## 📸 Application Preview

### 1. Visual Lab Shelves & Live Search
![Main Dashboard](1.png)

### 2. Smart Registration Form (Auto-Fill)
![New Bottle Modal](2.png)

### 3. Quick Reagent Consumption Dialog
![Usage Dialog](3.png)

### 4. Automated & Manual Shopping List
![Shopping List](4.png)

## 🚀 How to Run

1. Make sure **Python 3.x** is installed on your system.
2. Download or clone this repository.
3. Run the application from your terminal or IDE (e.g., Spyder, VS Code):
   ```bash
   python lab_inventory.py
