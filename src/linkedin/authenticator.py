from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

class Authenticator:
    def __init__(self, username, password, driver):
        self.username = username
        self.password = password
        self.driver = driver

    def login(self):
        self.driver.get("https://www.linkedin.com/login")
        time.sleep(2)
        username_input = self.driver.find_element(By.ID, "username")
        password_input = self.driver.find_element(By.ID, "password")
        username_input.send_keys(self.username)
        password_input.send_keys(self.password)
        password_input.send_keys(Keys.RETURN)
        time.sleep(3)
        # Navigate to jobs page after login
        self.driver.get("https://www.linkedin.com/jobs/")
        time.sleep(2)

    def logout(self):
        self.driver.get("https://www.linkedin.com/m/logout/")
        time.sleep(2)