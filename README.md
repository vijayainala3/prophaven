# 🏠 PropHaven - Advanced Real Estate Marketplace

**PropHaven** is a professional real estate platform designed to connect property sellers with buyers. It features a unique **Automated Approval Workflow** where sellers submit properties, admins approve them via email, and listings go live automatically after payment.

🔴 **Live Demo:** [http://prophaven.pythonanywhere.com](http://prophaven.pythonanywhere.com)

## 🚀 Key Features

### ⚡ Automated Workflow
1.  **Seller Request:** External users submit property details + photos via a public form.
2.  **Email Notification:** Admin receives an email with "Approve" or "Reject" links.
3.  **Payment Gateway:** Upon approval, seller receives a payment link (Razorpay).
4.  **Auto-Publish:** Once payment is verified, the property is automatically listed on the site.

### 🛡️ Security & Roles
* **Role-Based Access:** Distinct dashboards for Customers vs. Owners.
* **Two-Factor Authentication (2FA):** Admin login is protected by Email OTP.
* **Secure Payments:** Razorpay signature verification ensures transactions are legitimate.

### 👤 User Experience
* **Advanced Search:** Filter homes by price, city, and amenities.
* **Wishlist:** Users can save favorite properties.
* **Inquiry System:** Direct messaging system between buyers and agents.

## 🛠️ Tech Stack
* **Backend:** Python, Django
* **Database:** SQLite (Local) / PostgreSQL (Prod)
* **Payments:** Razorpay API
* **Email:** SMTP (Gmail Integration)
* **Frontend:** HTML5, CSS3, Bootstrap 5

## 📦 How to Run Locally

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/vijayainala3/PropHaven-RealEstate.git](https://github.com/vijayainala3/PropHaven-RealEstate.git)
    ```
2.  **Create Virtual Env:**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```
3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Run Migrations:**
    ```bash
    python manage.py migrate
    ```
5.  **Start Server:**
    ```bash
    python manage.py runserver
    ```

## 👤 Author
**Vijay Inala**