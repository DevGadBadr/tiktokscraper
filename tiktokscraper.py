from myfunctions import *
from selenium import webdriver

sendstatus('TikTok Scraper Started.')
# Initiate Chrome
chrome_options = webdriver.ChromeOptions()
userfolder = os.path.dirname(os.path.abspath(__file__))  # Get the current directory of your project
userfolder = os.path.join(userfolder, "userprofile")
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
# chrome_options.add_argument("--headless")  # Run in headless mode
chrome_options.add_argument("--no-sandbox")  # Bypass OS security model
chrome_options.add_argument("--disable-dev-shm-usage")  # Overcome limited resource problems
chrome_options.add_argument("--disable-gpu")  # Disable GPU hardware acceleration
chrome_options.add_argument("--window-size=1920x1080")  # Set window size
# chrome_options.add_argument(f"user-data-dir={userfolder}")
chrome_options.add_argument(f"user-agent={user_agent}")

driver = webdriver.Chrome(options=chrome_options)

driver.get("https://www.tiktok.com")

# Load cookies
with open("cookies.json", "r") as f:
    cookies = json.load(f)
for cookie in cookies:
    driver.add_cookie(cookie)
    
# Clean messages
with open('messages.json', 'r') as f:
    data = json.load(f)
if len(data['messages']) > 200:
    data['messages'] = []
with open('messages.json', 'w') as f:
    json.dump(data, f)

scrape_tiktok_data(driver=driver,connection=connectDataBase(),total=readTotal())