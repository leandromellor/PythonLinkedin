from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class JobScraper:
    def __init__(self, driver):
        self.driver = driver

    def scrape_jobs(self, search_query, location):
        print(f"🔍 Searching for: {search_query} in Remote")
        
        try:
            # Navigate to jobs page with Easy Apply filter
            url = f"https://www.linkedin.com/jobs/search/?keywords={search_query}&location={location}&f_AL=true"
            print(f"🌐 Navigating to: {url}")
            
            self.driver.get(url)
            print("⏳ Waiting for page to load...")
            time.sleep(5)
            
            # Find job cards using the selector that worked
            job_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-job-id]")
            print(f"🔍 Found {len(job_elements)} job cards")
            
            if not job_elements:
                print("❌ No job cards found!")
                return []
            
            jobs = []
            
            # Process each job card by clicking on it
            for i, job_element in enumerate(job_elements[:5]):  # Limit to first 5
                print(f"📋 Processing job {i+1}...")
                
                try:
                    # Scroll job card into view
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", job_element)
                    time.sleep(1)
                    
                    # Click on the job card to load job details
                    job_element.click()
                    print(f"✅ Clicked on job card {i+1}")
                    time.sleep(3)  # Wait for job details to load
                    
                    # Now look for Easy Apply button in the job details panel
                    easy_apply_selectors = [
                        ".jobs-apply-button",
                        "button.jobs-apply-button", 
                        "button[aria-label*='Easy Apply']",
                        ".jobs-unified-top-card__primary-description-container .jobs-apply-button",
                        ".jobs-details__main-content .jobs-apply-button"
                    ]
                    
                    easy_apply_button = None
                    for selector in easy_apply_selectors:
                        try:
                            easy_apply_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if easy_apply_button.is_displayed():
                                print(f"✅ Found Easy Apply button with selector: {selector}")
                                break
                        except:
                            continue
                    
                    # Also try XPath approach
                    if not easy_apply_button:
                        try:
                            easy_apply_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Easy Apply')]")
                            if easy_apply_button.is_displayed():
                                print("✅ Found Easy Apply button with XPath")
                        except:
                            pass
                    
                    if easy_apply_button:
                        # Get job title from the job details panel
                        title = "Unknown Job"
                        job_url = self.driver.current_url
                        
                        title_selectors = [
                            ".jobs-unified-top-card__job-title",
                            "h1.jobs-unified-top-card__job-title",
                            ".job-details-jobs-unified-top-card__job-title",
                            ".jobs-unified-top-card__job-title a"
                        ]
                        
                        for title_selector in title_selectors:
                            try:
                                title_element = self.driver.find_element(By.CSS_SELECTOR, title_selector)
                                title = title_element.text.strip()
                                break
                            except:
                                continue
                        
                        jobs.append({
                            "title": title,
                            "link": job_url
                        })
                        print(f"✅ Added Easy Apply job: {title}")
                        
                    else:
                        print(f"⏭️ Job {i+1}: No Easy Apply button found in job details")
                        
                        # Debug: Show what buttons are in the job details panel
                        all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                        visible_buttons = []
                        for btn in all_buttons:
                            if btn.is_displayed() and btn.text.strip():
                                visible_buttons.append(f"'{btn.text.strip()}'")
                        
                        print(f"🔍 Visible buttons in job details: {visible_buttons[:5]}")  # Show first 5
                        
                except Exception as e:
                    print(f"❌ Error processing job {i+1}: {e}")
                    continue
            
            print(f"📊 Successfully found {len(jobs)} Easy Apply jobs")
            return jobs
            
        except Exception as e:
            print(f"❌ Error in scrape_jobs: {e}")
            import traceback
            traceback.print_exc()
            return []

    def filter_jobs(self, job_listings, criteria):
        """Filter jobs based on criteria"""
        filtered_jobs = []
        for job in job_listings:
            if all(criterion.lower() in job['title'].lower() for criterion in criteria):
                filtered_jobs.append(job)
        return filtered_jobs