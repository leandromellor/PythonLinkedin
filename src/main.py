import os
from linkedin.authenticator import Authenticator
from linkedin.job_scraper import JobScraper
from linkedin.job_applier import JobApplier
from linkedin.utils import send_notification
import time
from selenium import webdriver
from config.settings import LINKEDIN_USERNAME, LINKEDIN_PASSWORD

def main():
    print("🚀 Starting LinkedIn Easy Apply automation...")
    
    driver = None
    
    try:
        # Initialize WebDriver with basic options
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(30)
        driver.implicitly_wait(5)
        
        print("✅ WebDriver initialized")
        
        # Get credentials from settings.py
        username = LINKEDIN_USERNAME
        password = LINKEDIN_PASSWORD
        
        print("🔐 Logging in...")
        authenticator = Authenticator(username, password, driver)
        authenticator.login()
        print("✅ Login successful")
        
        # Wait a bit after login
        time.sleep(3)
        
        print("🔍 Starting job search...")
        search_query = "Software Engineer"
        location = "Remote"
        
        job_scraper = JobScraper(driver)
        job_listings = job_scraper.scrape_jobs(search_query, location)
        
        print(f"📊 Found {len(job_listings)} Easy Apply jobs")
        
        if not job_listings:
            print("❌ No Easy Apply jobs found")
            print(f"Current URL: {driver.current_url}")
            input("Press Enter to close browser...")
            return
        
        # Print first few jobs for verification
        for i, job in enumerate(job_listings[:3]):
            print(f"Job {i+1}: {job['title']}")
        
        # Check if resume exists
        resume_path = r"C:\Users\leand\PythonLinkedin\linkedin-job-applier\src\data\resume.pdf"
        if not os.path.exists(resume_path):
            print(f"❌ Resume not found at: {resume_path}")
            input("Press Enter to close browser...")
            return
        
        job_applier = JobApplier(authenticator, resume_path)
        
        # Apply to jobs one by one
        applied_count = 0
        for i, job in enumerate(job_listings):
            print(f"\n🎯 Applying to job {i+1}/{len(job_listings)}: {job['title']}")
            success = job_applier.apply_to_job(job)
            if success:
                applied_count += 1
                print(f"✅ Application {i+1} successful!")
            else:
                print(f"❌ Application {i+1} failed!")
            
            time.sleep(3)  # Wait between applications
        
        print(f"🏁 Completed! Successfully applied to {applied_count} out of {len(job_listings)} jobs")
        
    except Exception as e:
        print(f"❌ Main error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if driver:
            print("Press Enter to close browser...")
            input()
            driver.quit()

if __name__ == "__main__":
    main()