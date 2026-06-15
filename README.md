# Social Feed App

An engineering-focused social micro-blogging engine designed to optimize data-relational integrity and deliver real-time, seamless frontend user interactions without full-page reloads.

## Project Demo
[Watch the Live Video Demo Here](https://drive.google.com/file/d/1Q-HJNZLe_Z0w2vKaUzM1mRwOXRrBRXv4/preview)
---

## Key Features

* **Zero Full-Page Reloads:** Leveraged native JavaScript asynchronous fetch operations (AJAX) to seamlessly update the DOM during interactive micro-actions like liking and commenting.
* **Optimized Timeline Architecture:** Implemented a reverse-chronological global feed layout (`ordering = ['-created_at']`) providing structured timelines with efficient query retrieval schemas.
* **Comprehensive User Profiles:** Full CRUD capabilities for individual user posts, wrapped in a highly responsive and modern interface.

## Tech Stack

* **Backend:** Python, Django Web Framework
* **Frontend:** Native JavaScript (Fetch API, AJAX, DOM Manipulation), Tailwind CSS
* **Database:** PostgreSQL (Hosted via Neon)
* **Deployment:** Vercel

---

## How to Run Locally

1. Clone the repository:
```bash
   git clone [https://github.com/mohamed-hamaad/Social-App.git](https://github.com/mohamed-hamaad/Social-App.git)
