from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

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
            # Find and click Easy Apply button using jobs-apply-button class
            easy_apply_selectors = [
                ".jobs-apply-button",
                "button.jobs-apply-button",
                "button[class*='jobs-apply-button']"
            ]
            
            easy_apply_button = None
            for selector in easy_apply_selectors:
                try:
                    easy_apply_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    print(f"✅ Found Easy Apply button with selector: {selector}")
                    break
                except:
                    continue
            
            # Also try XPath approach
            if not easy_apply_button:
                try:
                    easy_apply_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'jobs-apply-button')]"))
                    )
                    print("✅ Found Easy Apply button with XPath")
                except:
                    pass
            
            if not easy_apply_button:
                print("❌ Easy Apply button not found")
                return False
            
            easy_apply_button.click()
            print("✅ Clicked Easy Apply button")
            time.sleep(2)
            
            # Handle the Easy Apply modal process
            step_count = 0
            max_steps = 5
            
            while step_count < max_steps:
                step_count += 1
                print(f"📝 Processing step {step_count}")
                
                # Handle any form elements
                self._handle_file_uploads()
                self._fill_required_fields()
                self._handle_form_elements()
                
                time.sleep(2)
                
                try:
                    # Look for Submit button
                    submit_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Submit application')]")
                    submit_button.click()
                    print(f"✅ Successfully submitted application for: {job['title']}")
                    time.sleep(3)
                    return True
                    
                except:
                    try:
                        # Look for Next button
                        next_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Next')]")
                        next_button.click()
                        print("➡️ Clicked Next")
                        time.sleep(2)
                        continue
                        
                    except:
                        try:
                            # Look for Review button
                            review_button = self.driver.find_element(By.XPATH, "//button[contains(., 'Review')]")
                            review_button.click()
                            print("👀 Clicked Review")
                            time.sleep(2)
                            continue
                            
                        except:
                            print(f"❌ No more buttons found at step {step_count}")
                            break
            
            print(f"❌ Could not complete application for: {job['title']}")
            self._close_modal()
            return False
            
        except Exception as e:
            print(f"❌ Error applying to {job['title']}: {e}")
            self._close_modal()
            return False

    def _handle_file_uploads(self):
        try:
            file_inputs = self.driver.find_elements(By.XPATH, "//input[@type='file']")
            for file_input in file_inputs:
                if file_input.is_displayed() and file_input.is_enabled():
                    if os.path.exists(self.resume_path):
                        file_input.send_keys(self.resume_path)
                        print("📄 Uploaded resume")
                        time.sleep(2)
        except Exception as e:
            print(f"File upload handling: {e}")

    def _fill_required_fields(self):
        try:
            phone_inputs = self.driver.find_elements(By.XPATH, "//input[contains(@id, 'phone') or contains(@name, 'phone')]")
            for phone_input in phone_inputs:
                if phone_input.is_displayed() and not phone_input.get_attribute('value'):
                    phone_input.send_keys("(555) 123-4567")  # Replace with your phone
                    print("📞 Filled phone number")
                    
        except Exception as e:
            print(f"Text field handling: {e}")

    def _handle_form_elements(self):
        try:
            radio_buttons = self.driver.find_elements(By.XPATH, "//input[@type='radio']")
            handled_groups = set()
            
            for radio in radio_buttons:
                if radio.is_displayed():
                    group_name = radio.get_attribute('name')
                    if group_name not in handled_groups:
                        radio.click()
                        handled_groups.add(group_name)
                        print(f"✅ Selected radio button")
                        
        except Exception as e:
            print(f"Form element handling: {e}")

    def _close_modal(self):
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

resume_path = r"C:\Users\leand\PythonLinkedin\linkedin-job-applier\src\data\resume.pdf"
if not os.path.exists(resume_path):
    print(f"❌ Resume not found at: {resume_path}")
    print("Please check the file path and make sure resume.pdf exists")
else:
    print(f"✅ Resume found at: {resume_path}")