# Smart City Complaint System — MCA Minor Project Report & Viva Guide

---

## 1. Project Abstract

The **Smart City Complaint System** is a web-based civic grievance management application built using Python, Django, SQLite, and Bootstrap 5. It digitizes the process of reporting and resolving everyday municipal issues such as garbage collection, water supply disruptions, road damage, streetlight failures, and drainage problems. Citizens can register, log in, submit complaints with location details, and track real-time resolution statuses (`Pending`, `In Progress`, `Resolved`). Municipal administrators can log in through Django's role-based authentication system, view system-wide complaint statistics, inspect citizen details, update complaint statuses, and delete invalid records.

---

## 2. Introduction

Rapid urbanization has increased the volume of civic infrastructure issues in cities. Traditional complaint mechanisms—such as physical registers, phone hotlines, or paper forms—lack transparency, accountability, and easy status tracking. The Smart City Complaint System provides a centralized, responsive web portal that bridges the communication gap between citizens and municipal authorities.

---

## 3. Problem Statement

Citizens often face delays and uncertainty when reporting civic problems because:
- Physical complaint offices require travel and operate only during fixed hours.
- Paper-based records are prone to misplacement and lack unique tracking IDs.
- Citizens have no straightforward way to check whether their complaint is pending, under review, or resolved.
- Administrators lack a consolidated dashboard to monitor pending vs. resolved complaints.

---

## 4. Objectives

- To digitize civic complaint registration and management.
- To provide secure role-based access for **Citizens** and **Administrators** using Django's built-in authentication.
- To assign a unique ID and automatic `Pending` status to every new complaint.
- To calculate dynamic complaint statistics (`Total`, `Pending`, `In Progress`, `Resolved`) directly from SQLite.
- To offer a clean, responsive, beginner-friendly web interface using Bootstrap 5.

---

## 5. Existing System

In the existing manual or semi-digital system:
- Citizens visit municipal ward offices or call helpline numbers.
- Staff manually log complaints in ledgers or spreadsheets.
- No automated status updates or personal complaint history are available to citizens.
- Searching, filtering, and auditing complaints across departments is time-consuming.

---

## 6. Proposed System

The proposed **Smart City Complaint System** replaces manual tracking with a structured web application:
- **Self-Service Citizen Portal:** Citizens register online, submit complaints by category and location, and monitor status updates anytime.
- **Centralized Admin Dashboard:** Staff users view all complaints, citizen contact details, and live counts, and update statuses or remove duplicate/invalid entries.
- **Strict Access Control:** Citizens can only view their own complaints; only staff users can access the admin dashboard or modify statuses.

---

## 7. Hardware and Software Requirements

### Hardware Requirements (Minimum)
- **Processor:** Dual-Core 2.0 GHz or higher
- **RAM:** 4 GB (8 GB recommended)
- **Storage:** 500 MB free disk space
- **Display:** 1366 x 768 resolution or higher

### Software Requirements
- **Operating System:** Windows 10/11, macOS, or Linux
- **Programming Language:** Python 3.10+
- **Web Framework:** Django 6.x
- **Database:** SQLite3 (bundled with Python)
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons
- **Browser:** Google Chrome, Mozilla Firefox, Microsoft Edge, or Safari

---

## 8. System Architecture

The application follows Django's **MVT (Model-View-Template)** architecture:

```mermaid
flowchart LR
    User["Citizen / Admin Browser"] -->|HTTP Request| URLs["URL Dispatcher (urls.py)"]
    URLs -->|Routes to| Views["Views & Business Logic (views.py)"]
    Views -->|Validates Input| Forms["Django Forms (forms.py)"]
    Views -->|ORM Queries| Models["Models (models.py)"]
    Models -->|SQL| DB[("SQLite3 (db.sqlite3)")]
    Views -->|Context Data| Templates["Django Templates (HTML + Bootstrap 5)"]
    Templates -->|HTTP Response| User
```

---

## 9. ER Diagram

```mermaid
erDiagram
    AUTH_USER {
        int id PK
        string username
        string first_name
        string last_name
        string email
        string password
        boolean is_staff
    }
    COMPLAINTS_COMPLAINT {
        int id PK
        int user_id FK
        string category
        text description
        string location
        string status
        datetime created_at
    }
    AUTH_USER ||--o{ COMPLAINTS_COMPLAINT : submits
```

---

## 10. Database Table Descriptions

### Table 1: `auth_user` (Django Built-in User Model)
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | Primary Key, Auto Increment | Unique user identifier |
| `username` | Varchar(150) | Unique, Not Null | Login username |
| `first_name` | Varchar(150) | Not Null | User's first name |
| `last_name` | Varchar(150) | Not Null | User's last name |
| `email` | Varchar(254) | Not Null | User's email address |
| `password` | Varchar(128) | Not Null | PBKDF2-hashed password |
| `is_staff` | Boolean | Default False | Grants admin dashboard access |

### Table 2: `complaints_complaint` (`Complaint` Model)
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | Primary Key, Auto Increment | Unique complaint ID |
| `user_id` | Integer | Foreign Key -> `auth_user.id` (CASCADE) | Citizen who submitted the complaint |
| `category` | Varchar(50) | Not Null, Choices | Garbage Collection, Water Supply, Road Damage, Streetlight Issues, Drainage Problems, Other |
| `description` | Text | Not Null | Detailed issue description |
| `location` | Varchar(200) | Not Null | Area/street/ward of the issue |
| `status` | Varchar(20) | Not Null, Default `'Pending'` | `Pending`, `In Progress`, or `Resolved` |
| `created_at` | DateTime | Auto-populated on insert | Timestamp of submission |

---

## 11. Data Flow Diagram (Level 0 & Level 1)

```mermaid
flowchart TD
    Citizen["Citizen"] -->|Register / Login| Auth["1.0 Authentication"]
    Admin["Administrator"] -->|Login| Auth
    Auth -->|Verified Citizen| Submit["2.0 Submit Complaint"]
    Submit -->|Store with Pending Status| DB[("Complaint DB")]
    Citizen -->|View Status| Track["3.0 Track My Complaints"]
    DB -->|User-filtered Records| Track
    Admin -->|View All & Update Status| Manage["4.0 Admin Management"]
    DB <-->|Read / Update / Delete| Manage
```

---

## 12. Module Descriptions

1. **Authentication Module (`register`, `user_login`, `LogoutView`):** Handles citizen registration with password hashing and email uniqueness checks, plus role-aware login redirection (`dashboard` for citizens, `admin_dashboard` for staff).
2. **Citizen Dashboard Module (`dashboard`):** Displays dynamically calculated counts (`Total`, `Pending`, `In Progress`, `Resolved`) and the 5 most recent complaints for the logged-in citizen.
3. **Complaint Submission & Tracking Module (`submit_complaint`, `my_complaints`, `complaint_detail`):** Validates category, location, and description, assigns `Pending` status automatically, and enforces ownership checks so citizens only view their own records.
4. **Administrator Management Module (`admin_dashboard`, `update_complaint_status`, `delete_complaint`):** Protected by `@staff_required`, allowing administrators to view all complaints, inspect citizen details, update statuses, and delete complaints via CSRF-protected POST requests.

---

## 13. Screenshots Checklist (For Project Report)

Capture and include screenshots of:
1. Home Page (hero section + 6 complaint category cards)
2. Citizen Registration Page (including validation error example)
3. Login Page
4. Citizen Dashboard (stat cards + recent complaints table)
5. Submit Complaint Page
6. My Complaints Page
7. Complaint Details Page
8. Admin Dashboard (all complaints + action buttons)
9. Update Complaint Status Page
10. Citizen Dashboard after status change (showing `Resolved` badge)

---

## 14. Testing and Results

Automated unit and integration tests in `complaints/tests.py` (`python manage.py test -v 2`) verify:

| Test Case | Scenario Tested | Expected Result | Status |
|---|---|---|---|
| `test_home_page_loads` | Public access to home page | HTTP 200, categories visible | Pass |
| `test_citizen_registration_success_and_duplicate_email` | Valid signup + duplicate email check | User created; duplicate rejected | Pass |
| `test_citizen_login_and_logout` | Login & POST logout | Redirects to dashboard/home | Pass |
| `test_submit_complaint_and_validation` | Short input rejected; valid saved | Default status `Pending` set | Pass |
| `test_citizen_complaint_visibility_and_isolation` | Citizen views own vs. other's complaint | Own: 200; Other's: 403 Forbidden | Pass |
| `test_dashboard_statistics_dynamic` | Stat counts after adding complaints | Counts match DB records | Pass |
| `test_admin_access_restrictions` | Anonymous & non-staff access to admin URLs | Anonymous -> Login; Citizen -> 403 | Pass |
| `test_admin_can_view_update_and_delete_complaints` | Admin updates status & deletes record | DB updated and reflected | Pass |

---

## 15. Conclusion

The **Smart City Complaint System** successfully digitizes the civic grievance lifecycle using a clean, secure, and maintainable Django architecture. It fulfills all functional and security requirements for an MCA Minor Project without unnecessary complexity.

---

## 16. Future Scope

- Email or SMS notifications when a complaint status changes.
- Image/photo upload support for citizens to attach evidence of civic issues.
- Search, date-range filtering, and CSV/PDF report export on the Admin Dashboard.
- Ward-wise assignment to specific municipal officers.

---

## 17. Bibliography

- Django Official Documentation: https://docs.djangoproject.com/
- Bootstrap 5 Documentation: https://getbootstrap.com/docs/5.3/
- Bootstrap Icons: https://icons.getbootstrap.com/
- SQLite Documentation: https://www.sqlite.org/docs.html

---

## 18. Important MCA Viva Questions and Answers

1. **Q: Why did you choose Django for this project?**  
   **A:** Django provides a built-in MVT architecture, ORM, admin interface, CSRF protection, and secure password hashing out of the box, which makes development fast and secure.
2. **Q: What is the difference between MVC and Django's MVT?**  
   **A:** In MVT (Model-View-Template), the **Model** handles data, the **View** handles business logic (like a Controller in MVC), and the **Template** handles presentation (like a View in MVC).
3. **Q: How are passwords stored in your database?**  
   **A:** Passwords are never stored in plain text. Django's `UserCreationForm` and `User` model hash passwords using PBKDF2 with SHA-256 and a random salt.
4. **Q: How do you prevent one citizen from viewing another citizen's complaint?**  
   **A:** In `complaint_detail`, we check `if not request.user.is_staff and complaint.user != request.user: raise PermissionDenied`, which returns HTTP 403 Forbidden.
5. **Q: How do you restrict the Admin Dashboard to administrators only?**  
   **A:** Using a custom `@staff_required` decorator that combines `@login_required` with a check on `request.user.is_staff`, raising `PermissionDenied` (403) for non-staff users.
6. **Q: Why is CSRF protection important, especially on the logout and delete actions?**  
   **A:** CSRF tokens (`{% csrf_token %}`) ensure that state-changing POST requests (like submitting, updating, deleting complaints, or logging out) originate from our own site's forms and not a malicious third-party page.
7. **Q: What happens when a citizen submits a new complaint?**  
   **A:** The form validates `category`, `location`, and `description`, sets `complaint.user = request.user` and `complaint.status = 'Pending'`, and saves it to SQLite with an auto-generated `id` and `created_at` timestamp.
8. **Q: How are dashboard statistics calculated?**  
   **A:** Dynamically on every page load using Django ORM queries (`queryset.count()`, `queryset.filter(status='Pending').count()`, etc.) so updates are reflected immediately.
