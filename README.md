# 📊 Smart Sales & Inventory Management System

A Flask-based web application designed to manage and analyze **sales, inventory, and supplier data** efficiently. This project provides APIs and a simple frontend interface to track stock, monitor sales, and generate insights.

---

## 🚀 Features

- 📦 Inventory Management  
- 💰 Sales Tracking  
- 📈 Data Analysis via APIs  
- 🧾 CSV-based Data Storage  
- 🌐 Web Interface using Flask Templates  
- 🔄 Real-time Data Fetching (API endpoints)  

---

## 🛠️ Tech Stack

- **Backend:** Python (Flask)  
- **Frontend:** HTML, CSS (Jinja Templates)  
- **Database:** CSV Files (Lightweight storage)  

### Libraries Used:
- pandas  
- Flask  

---

## 📂 Project Structure

```
project/
│── app.py                  # Main Flask application
│── requirements.txt       # Python dependencies
│── sales_inventory.csv    # Sample sales data
│── data/                  # Data storage folder
│   ├── inventory_data.csv
│   ├── sales_data.csv
│   └── supplier_data.csv
│
├── templates/             # HTML templates
│   ├── index.html
│   └── sales_entry.html
│
└── static/                # CSS/JS (if present)
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it:

- **Windows**
```bash
venv\Scripts\activate
```

- **Mac/Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in browser

```
http://127.0.0.1:5000/
```

---

## 🔌 API Endpoints

### 📊 Get Sales Data

```
GET /api/sales
```

Returns sales records from CSV.

---

### 📈 Get Summary Data

```
GET /api/summary
```

Returns aggregated insights such as totals and metrics.

---

## 🧠 Key Functionalities

- Reads and processes CSV data using **pandas**  
- Computes available inventory dynamically:

```
Available Stock = Stock on Hand + In Transit - Reserved
```

- Provides structured JSON responses for frontend or external use  

---

## 📌 Use Cases

- Small business inventory tracking  
- Sales data analysis  
- Academic / mini projects  
- Backend API practice with Flask  

---

## ⚠️ Limitations

- Uses CSV instead of a database (not suitable for large-scale applications)  
- Basic UI (can be improved)  
- No authentication system  

---

## 🔮 Future Improvements

- Integrate database (MySQL / MongoDB)  
- Add authentication & user roles  
- Improve UI/UX with modern frontend frameworks  
- Add dashboards and charts  
- Deploy on cloud platforms (Render / AWS / Heroku)  

---

## 👨‍💻 Author

**Soham Sutar**

---

## 📜 License

This project is open-source and available under the MIT License.

---

## ⭐ Support

If you found this project helpful, consider giving it a ⭐ on GitHub!
