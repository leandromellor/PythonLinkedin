# settings.py

LINKEDIN_USERNAME = 
LINKEDIN_PASSWORD = 
JOB_SEARCH_KEYWORDS = ["Python", "Developer", "Remote"]
APPLICATION_TIMEOUT = 10  # seconds
MAX_APPLICATIONS_PER_DAY = 5
NOTIFICATION_EMAIL = "test@test.com"

# Technology Experience (in years)
TECH_EXPERIENCE = {
    "Python": 1,
    "JavaScript": 1,
    "Java": 1,
    "React": 2,
    "Node.js": 2,
    "SQL": 1,
    "AWS": 1,
    "PowerShell": 5,
    "Amazon Web Services (AWS)": 1,
    "Microsoft Azure": 7,
    "Azure": 7,
    "Docker": 1,
    "Kubernetes": 1,
    "Git": 3,
    "Linux": 2,
    "HTML": 1,
    "CSS": 1,
    "MongoDB": 1,
    "PostgreSQL": 2,
    "REST API": 2,
    "GraphQL": 1,
    "CI/CD": 1,
    "Agile": 3,
    "Scrum": 2,
    "Cloud Infrastructure": 7,
    "GitHub": 5
}

# Default experience for unlisted technologies
DEFAULT_EXPERIENCE_YEARS = 1

# Personal Information for applications
PERSONAL_INFO = {
    "phone": "(+55) 042998-471222",  # Replace with your phone
    "address": "Your City, State",
    "linkedin_profile": "https://linkedin.com/in/yourprofile",
    "portfolio_website": "https://yourwebsite.com"
}

# Common application responses
APPLICATION_RESPONSES = {
    "cover_letter": "I am excited about this opportunity and believe my skills and experience make me a strong candidate for this position.",
    "why_interested": "I am passionate about technology and excited to contribute to your team's success.",
    "salary_expectation": "Negotiable",
    "availability": "Available immediately",
    "work_authorization": "Yes",  # or "No" if you need sponsorship
    "willing_to_relocate": "Yes"
}

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
import time
import os
import re
from config.settings import TECH_EXPERIENCE, DEFAULT_EXPERIENCE_YEARS, PERSONAL_INFO, APPLICATION_RESPONSES

class JobScraper:
    def __init__(self, driver):
        self.driver = driver

    def scrape_jobs(self, search_query, location):
        # Navigate to LinkedIn jobs search
        url = f"https://www.linkedin.com/jobs/search/?keywords={search_query}&location={location}&f_AL=true"
        self.driver.get(url)
        time.sleep(5)  # Wait for page to load
        
        # Scroll to load more jobs
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        
        # Try multiple selectors for job cards
        job_elements = []
        selectors = [
            ".job-search-card",
            ".jobs-search-results__list-item",
            ".job-card-container",
            "[data-job-id]"
        ]
        
        for selector in selectors:
            job_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
            if job_elements:
                print(f"Found {len(job_elements)} job cards using selector: {selector}")
                break
        
        if not job_elements:
            print("No job cards found with any selector")
            return []
        
        jobs = []
        for job_element in job_elements:
            try:
                # Look for Easy Apply button
                easy_apply_buttons = job_element.find_elements(By.XPATH, ".//span[contains(text(), 'Easy Apply')]")
                if not easy_apply_buttons:
                    easy_apply_buttons = job_element.find_elements(By.CSS_SELECTOR, ".jobs-apply-button")
                
                if easy_apply_buttons:
                    # Get job title and link
                    title_element = job_element.find_element(By.CSS_SELECTOR, "h3 a, .job-card-list__title, [data-test-job-title]")
                    title = title_element.text.strip()
                    job_link = title_element.get_attribute('href')
                    
                    jobs.append({
                        "title": title,
                        "link": job_link
                    })
                    print(f"Found Easy Apply job: {title}")
                    
            except Exception as e:
                print(f"Error processing job card: {e}")
                continue
        
        return jobs

class JobApplier:
    def __init__(self, authenticator, resume_path):
        self.authenticator = authenticator
        self.driver = authenticator.driver
        self.resume_path = os.path.abspath(resume_path)

    def apply_to_job(self, job):
        print(f"🎯 Applying to: {job['title']}")
        self.driver.get(job["link"])
        time.sleep(3)
        
        try:
            # Find and click Easy Apply button
            easy_apply_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".jobs-apply-button"))
            )
            easy_apply_button.click()
            print("✅ Clicked Easy Apply button")
            time.sleep(2)
            
            # Handle the Easy Apply modal process
            step_count = 0
            max_steps = 5
            
            while step_count < max_steps:
                step_count += 1
                print(f"📝 Processing step {step_count}")
                
                # Handle all form elements
                self._handle_file_uploads()
                self._fill_personal_info()
                self._handle_experience_questions()
                self._handle_dropdown_questions()
                self._handle_radio_buttons()
                self._handle_text_areas()
                self._handle_checkboxes()
                
                time.sleep(2)
                
                # Try to proceed to next step or submit
                if self._try_submit():
                    return True
                elif self._try_next():
                    continue
                elif self._try_review():
                    continue
                else:
                    print(f"❌ No more buttons found at step {step_count}")
                    break
            
            print(f"❌ Could not complete application for: {job['title']}")
            self._close_modal()
            return False
            
        except Exception as e:
            print(f"❌ Error applying to {job['title']}: {e}")
            self._close_modal()
            return False

    def _handle_experience_questions(self):
        """Handle experience questions using TECH_EXPERIENCE mapping"""
        try:
            # Look for experience input fields
            experience_inputs = self.driver.find_elements(By.XPATH, 
                "//input[@type='number'] | //input[contains(@placeholder, 'year')] | //input[contains(@placeholder, 'experience')]")
            
            for input_field in experience_inputs:
                if input_field.is_displayed() and not input_field.get_attribute('value'):
                    # Try to determine what technology this question is about
                    parent_text = input_field.find_element(By.XPATH, ".//..//..").text.lower()
                    
                    years_experience = DEFAULT_EXPERIENCE_YEARS
                    
                    # Check if any technology keyword is in the question
                    for tech, years in TECH_EXPERIENCE.items():
                        if tech.lower() in parent_text:
                            years_experience = years
                            print(f"🔧 Found {tech} experience question - answering {years} years")
                            break
                    
                    input_field.clear()
                    input_field.send_keys(str(years_experience))
                    time.sleep(1)
                    
        except Exception as e:
            print(f"Experience questions handling: {e}")

    def _handle_dropdown_questions(self):
        """Handle dropdown questions"""
        try:
            dropdowns = self.driver.find_elements(By.TAG_NAME, "select")
            
            for dropdown in dropdowns:
                if dropdown.is_displayed():
                    select = Select(dropdown)
                    options = select.options
                    
                    # Skip if already selected
                    if select.first_selected_option.text != options[0].text:
                        continue
                    
                    # Get question context
                    parent_text = dropdown.find_element(By.XPATH, ".//..//..").text.lower()
                    
                    # Handle common dropdown questions
                    if any(word in parent_text for word in ['experience', 'years']):
                        # Try to find appropriate experience level
                        for option in options[1:]:  # Skip first (usually "Select...")
                            if any(year in option.text for year in ['1-2', '2-3', '1-3']):
                                select.select_by_visible_text(option.text)
                                print(f"📊 Selected experience: {option.text}")
                                break
                    
                    elif 'authorization' in parent_text or 'eligible' in parent_text:
                        # Work authorization
                        for option in options[1:]:
                            if 'yes' in option.text.lower() or 'authorized' in option.text.lower():
                                select.select_by_visible_text(option.text)
                                print(f"✅ Selected work authorization: {option.text}")
                                break
                    
                    elif 'relocate' in parent_text or 'willing' in parent_text:
                        # Relocation
                        willing = APPLICATION_RESPONSES.get('willing_to_relocate', 'Yes')
                        for option in options[1:]:
                            if willing.lower() in option.text.lower():
                                select.select_by_visible_text(option.text)
                                print(f"🏠 Selected relocation: {option.text}")
                                break
                    
                    time.sleep(1)
                    
        except Exception as e:
            print(f"Dropdown handling: {e}")

    def _fill_personal_info(self):
        """Fill personal information fields"""
        try:
            # Phone number
            phone_inputs = self.driver.find_elements(By.XPATH, 
                "//input[contains(@id, 'phone') or contains(@name, 'phone') or contains(@placeholder, 'phone')]")
            
            for phone_input in phone_inputs:
                if phone_input.is_displayed() and not phone_input.get_attribute('value'):
                    phone_input.clear()
                    phone_input.send_keys(PERSONAL_INFO['phone'])
                    print(f"📞 Filled phone: {PERSONAL_INFO['phone']}")
                    
        except Exception as e:
            print(f"Personal info handling: {e}")

    def _handle_text_areas(self):
        """Handle text areas like cover letters"""
        try:
            text_areas = self.driver.find_elements(By.TAG_NAME, "textarea")
            
            for textarea in text_areas:
                if textarea.is_displayed() and not textarea.get_attribute('value').strip():
                    parent_text = textarea.find_element(By.XPATH, ".//..//..").text.lower()
                    
                    if any(word in parent_text for word in ['cover', 'letter', 'why', 'interest']):
                        textarea.clear()
                        textarea.send_keys(APPLICATION_RESPONSES['cover_letter'])
                        print("📝 Filled cover letter")
                    
                    time.sleep(1)
                    
        except Exception as e:
            print(f"Text area handling: {e}")

    def _handle_radio_buttons(self):
        """Handle radio button questions"""
        try:
            radio_groups = {}
            radios = self.driver.find_elements(By.XPATH, "//input[@type='radio']")
            
            for radio in radios:
                if radio.is_displayed():
                    name = radio.get_attribute('name')
                    if name not in radio_groups:
                        radio_groups[name] = []
                    radio_groups[name].append(radio)
            
            for group_name, group_radios in radio_groups.items():
                # Check if any radio in group is already selected
                if any(radio.is_selected() for radio in group_radios):
                    continue
                
                # Get context for this radio group
                parent_text = group_radios[0].find_element(By.XPATH, ".//..//..").text.lower()
                
                # Default to first option (usually "Yes")
                selected = False
                for radio in group_radios:
                    radio_text = radio.find_element(By.XPATH, ".//following-sibling::*").text.lower()
                    
                    if 'authorization' in parent_text and 'yes' in radio_text:
                        radio.click()
                        print("✅ Selected work authorization: Yes")
                        selected = True
                        break
                    elif 'relocate' in parent_text and APPLICATION_RESPONSES['willing_to_relocate'].lower() in radio_text:
                        radio.click()
                        print(f"🏠 Selected relocation: {APPLICATION_RESPONSES['willing_to_relocate']}")
                        selected = True
                        break
                
                if not selected and group_radios:
                    # Default to first option
                    group_radios[0].click()
                    print(f"✅ Selected default radio option")
                    
        except Exception as e:
            print(f"Radio button handling: {e}")

    def _handle_file_uploads(self):
        """Handle file uploads"""
        try:
            file_inputs = self.driver.find_elements(By.XPATH, "//input[@type='file']")
            for file_input in file_inputs:
                if file_input.is_displayed() and os.path.exists(self.resume_path):
                    file_input.send_keys(self.resume_path)
                    print("📄 Uploaded resume")
                    time.sleep(2)
        except Exception as e:
            print(f"File upload handling: {e}")

    def _handle_checkboxes(self):
        """Handle checkboxes"""
        try:
            checkboxes = self.driver.find_elements(By.XPATH, "//input[@type='checkbox']")
            for checkbox in checkboxes:
                if checkbox.is_displayed() and not checkbox.is_selected():
                    parent_text = checkbox.find_element(By.XPATH, ".//..//..").text.lower()
                    if any(word in parent_text for word in ['agree', 'terms', 'consent', 'privacy']):
                        checkbox.click()
                        print("☑️ Accepted terms/privacy")
        except Exception as e:
            print(f"Checkbox handling: {e}")

    def _try_submit(self):
        """Try to submit the application"""
        try:
            submit_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Submit application')]")
            submit_button.click()
            print("✅ Successfully submitted application!")
            time.sleep(3)
            return True
        except:
            return False

    def _try_next(self):
        """Try to click Next button"""
        try:
            next_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Next')]")
            next_button.click()
            print("➡️ Clicked Next")
            time.sleep(2)
            return True
        except:
            return False

    def _try_review(self):
        """Try to click Review button"""
        try:
            review_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Review')]")
            review_button.click()
            print("👀 Clicked Review")
            time.sleep(2)
            return True
        except:
            return False

    def _close_modal(self):
        """Close the application modal"""
        try:
            close_buttons = [
                "//button[@aria-label='Dismiss']",
                "//button[contains(@class, 'artdeco-modal__dismiss')]"
            ]
            
            for button_xpath in close_buttons:
                try:
                    close_button = self.driver.find_element(By.XPATH, button_xpath)
                    close_button.click()
                    print("❌ Closed application modal")
                    time.sleep(2)
                    return
                except:
                    continue
        except Exception as e:
            print(f"Modal close handling: {e}")