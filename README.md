# LinkedIn Job Applier

This project automates the process of applying for jobs on LinkedIn. It leverages web scraping techniques to retrieve job listings and submits applications using the user's resume.

## Project Structure

```
linkedin-job-applier
├── src
│   ├── main.py                # Entry point of the application
│   ├── linkedin
│   │   ├── authenticator.py   # Handles user authentication
│   │   ├── job_scraper.py     # Scrapes job listings from LinkedIn
│   │   ├── job_applier.py     # Automates the job application process
│   │   └── utils.py           # Utility functions
│   ├── config
│   │   └── settings.py        # Configuration settings
│   └── data
│       └── resume.pdf         # User's resume in PDF format
├── requirements.txt            # Project dependencies
├── README.md                   # Project documentation
└── .env                        # Environment variables
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone https://github.com/yourusername/linkedin-job-applier.git
   cd linkedin-job-applier
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Create a `.env` file in the root directory and add your LinkedIn credentials:
   ```
   LINKEDIN_USERNAME=your_username
   LINKEDIN_PASSWORD=your_password
   ```

## Usage Guidelines

1. **Run the application:**
   ```
   python src/main.py
   ```

2. **Follow the prompts to authenticate and apply for jobs.**

## Overview of Functionality

- **Authentication:** The application uses the `Authenticator` class to log in to LinkedIn using credentials stored in the `.env` file.
- **Job Scraping:** The `JobScraper` class retrieves job listings based on user-defined criteria.
- **Job Application:** The `JobApplier` class automates the application process by submitting the user's resume and any required information.
- **Utilities:** Utility functions in `utils.py` help load environment variables and send notifications after job applications are submitted.

## Note

This project is for educational purposes only. Please ensure compliance with LinkedIn's terms of service when using automation tools.