from selenium import webdriver
from selenium.webdriver.chrome.options import Options

opts = Options()
opts.add_argument("--headless=new")

driver = webdriver.Chrome(options=opts)

driver.get("https://hdqwalls.com/category/girls-wallpapers")

print(driver.title)
driver.quit()
