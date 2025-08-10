import time
import random
import string
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- IMPORTANT: Your local paths should already be correct ---
DRIVER_PATH = r'C:\Users\mrmak\Desktop\Google_form_automation\chromedriver-win64\chromedriver.exe'
BRAVE_PATH = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'

PROPER_NAMES = [
    "Aahan Sharma", "Aakash Singh", "Aarohi Patel", "Aashi Mehta", "Adah Shah", "Aditi Rao",
    "Advik Gupta", "Ahan Shetty", "Ajay Devgan", "Akshara Singh", "Alok Nath", "Aman Verma",
    "Amrita Rao", "Anil Kapoor", "Anjali Anand", "Ankit Tiwari", "Anupriya Goenka", "Anusha Dandekar",
    "Arjun Rampal", "Arshad Warsi", "Aruna Irani", "Athiya Shetty", "Atul Kulkarni", "Avinash Tiwary",
    "Ayushmann Khurrana", "Bhagyashree Das", "Bhumi Pednekar", "Boman Irani", "Daisy Shah", "Darshan Kumar",
    "Deepti Naval", "Dev Patel", "Dhruv Sehgal", "Diana Penty", "Dilip Joshi", "Dino Morea",
    "Disha Patani", "Divyendu Sharma", "Dulquer Salmaan", "Emraan Hashmi", "Esha Gupta", "Farhan Akhtar",
    "Fatima Sana Shaikh", "Gautam Gulati", "Govinda Ahuja", "Gulshan Grover", "Harman Baweja", "Himesh Reshammiya",
    "Huma Qureshi", "Ileana D'Cruz", "Imran Khan", "Irrfan Khan", "Jackie Shroff", "Jaideep Ahlawat",
    "Javed Jaffrey", "John Abraham", "Kalki Koechlin", "Kapil Sharma", "Kareena Kapoor", "Kay Kay Menon",
    "Kunal Khemu", "Lara Dutta", "Madhavan Nair", "Malaika Arora", "Mallika Sherawat", "Manav Kaul",
    "Mandira Bedi", "Manoj Pahwa", "Mrunal Thakur", "Nakuul Mehta", "Nargis Fakhri", "Nawazuddin Siddiqui",
    "Neil Nitin Mukesh", "Neha Dhupia", "Nimrat Kaur", "Nushrat Bharucha", "Paresh Rawal", "Parineeti Chopra",
    "Prabhu Deva", "Prachi Desai", "Prateik Babbar", "Preity Zinta", "Radhika Apte", "Rajkummar Rao",
    "Ranveer Singh", "Richa Chadda", "Rishi Kapoor", "Riteish Deshmukh", "Sanya Malhotra", "Saurabh Shukla",
    "Sayani Gupta", "Shahid Kapoor", "Sharman Joshi", "Shreyas Talpade", "Siddhant Chaturvedi", "Sonakshi Sinha",
    "Suniel Shetty", "Taher Shabbir", "Tusshar Kapoor", "Varun Dhawan", "Vidya Balan", "Vikrant Massey"
]

def generate_random_text(length=10):
    chars = string.ascii_lowercase + ' '
    return ''.join(random.choice(chars) for _ in range(length))

def fill_google_form(form_url, num_submissions=10):
    options = Options()
    options.binary_location = BRAVE_PATH
    # options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    service = Service(executable_path=DRIVER_PATH)
    driver = None

    try:
        driver = webdriver.Chrome(service=service, options=options)
        wait = WebDriverWait(driver, 10)
        names_to_use = random.sample(PROPER_NAMES, min(num_submissions, len(PROPER_NAMES)))

        for i, name in enumerate(names_to_use):
            print(f"--- Starting response {i + 1} of {len(names_to_use)} for: {name} ---")
            driver.get(form_url)
            time.sleep(2.5)
            question_blocks = driver.find_elements(By.XPATH, '//div[@role="listitem"]')

            for block in question_blocks:
                # --- START of the new error handling block ---
                try:
                    title_element = block.find_element(By.XPATH, './/div[@role="heading"]')
                    title = title_element.text.lower() if title_element.text else ""
                    answered = False

                    # Try to answer as a "Name" field
                    if 'name' in title:
                        try:
                            input_field = block.find_element(By.XPATH, './/input[@type="text"]')
                            input_field.send_keys(name)
                            answered = True
                        except Exception: pass
                    if answered: continue # Move to next block if answered

                    # Try to answer as a radio button question
                    radio_buttons = block.find_elements(By.XPATH, './/div[@role="radio"]')
                    if radio_buttons:
                        random.choice(radio_buttons).click()
                        answered = True
                    if answered: continue

                    # Try to answer as a checkbox question
                    checkboxes = block.find_elements(By.XPATH, './/div[@role="checkbox"]')
                    if checkboxes:
                        num_to_select = random.randint(1, len(checkboxes))
                        selected = random.sample(checkboxes, num_to_select)
                        for cb in selected:
                            cb.click()
                        answered = True
                    if answered: continue

                    # Try to answer as a short answer question (if not a name field)
                    short_answer = block.find_elements(By.XPATH, './/input[@type="text"]')
                    if short_answer:
                        short_answer[0].send_keys(generate_random_text(15))
                        answered = True
                    if answered: continue

                    # Try to answer as a paragraph question
                    paragraph = block.find_elements(By.XPATH, './/textarea')
                    if paragraph:
                        paragraph[0].send_keys(generate_random_text(80))
                        answered = True
                    if answered: continue

                except Exception as e:
                    # If anything goes wrong with the block, print a warning and continue
                    print(f"      -> Warning: Could not process a question. Error: {e}")
                    continue
                # --- END of the new error handling block ---

            time.sleep(1)
            submit_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//span[text()="Submit"]')))
            submit_button.click()
            wait.until(EC.url_contains("formResponse"))

        return f"Successfully submitted the form {len(names_to_use)} times."
    except Exception as e:
        print(f"An error occurred: {e}")
        return f"An error occurred during automation: {e}"
    finally:
        if driver:
            driver.quit()