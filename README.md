# 🎓 EduManage – School Management System

A modern, Django-based **multi-school management system** with role-based access, attendance tracking, fees management, and a beautiful UI.

---

## ✨ Key Features

- 🎯 **Multi-School Management**  
  Manage multiple schools from a single system with complete data isolation.

- 👥 **User Roles & Permissions**
  - Super Admin
  - School Admin
  - Teacher
  - Student
  - Parent  

  Role-based access control with decorators and school-based filtering.

- 🧑‍🎓 **Student Management**
  - Add, view, update, and delete student records  
  - Guardian details, class assignment, search & filters

- 👨‍🏫 **Teacher Management**
  - Manage teacher profiles, qualifications, salary info  
  - Assign subjects and classes

- 🏫 **Class & Subject Management**
  - Create and manage classes (grade/section, room, capacity)  
  - Manage subjects with credits, descriptions, and teacher links

- 🧾 **Fees Management**
  - Fee structures
  - Discounts
  - Payments  
  (Dedicated fees models, forms, and views)

- 📋 **Attendance System**
  - Bulk attendance per class  
  - Present / Absent / Late / Excused statuses  
  - Attendance dashboard, reports, and student history

- 🔐 **Authentication & Settings**
  - Custom `User` model with roles  
  - Login / Logout / Registration  
  - Profile page  
  - Settings page with password change

- 🎨 **Modern UI**
  - Glassmorphism + gradient cards  
  - Role-aware navigation & dashboards  
  - Fully responsive (desktop, tablet, mobile)

- 🗄 **Tech Stack**
  - Backend: Django 4.2.7
  - Database: MySQL
  - Frontend: HTML, CSS (Tailwind via CDN), JavaScript
  - Icons: Lucide

---

## ⚙️ Requirements

- 🐍 Python **3.8+**
- 🐬 MySQL Server
- `pip` (Python package manager)

---

## 🚀 Setup & Installation

### 1️⃣ Install Dependencies

```powershell
pip install -r requirements.txt