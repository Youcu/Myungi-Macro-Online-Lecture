from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from tqdm import tqdm
import re

class LectureParser:
    def __init__(self, driver):
        self.driver = driver

    def get_subject_link_list(self, subject_count):
        subjects = self.driver.find_elements(By.CSS_SELECTOR, ".sub_open")
        return [subject.get_attribute('onclick') for i, subject in enumerate(subjects, 1) if i <= subject_count]

    def dict_lecture_subject_name_lst(self, subject_list, home_link):
        dict_lecture_week_link = [[] for _ in range(len(subject_list))]
        subject_name_lst = []

        for i in tqdm(range(len(subject_list)), desc="🟠 Parsing Subject Name List"):
            self.driver.execute_script(subject_list[i])
            subject_name = self.driver.find_element(By.CSS_SELECTOR, '.welcome_subject').text
            subject_name_lst.append(subject_name)
            self.driver.find_element(By.CSS_SELECTOR, '#menu_lecture_weeks').click()

            soup = BeautifulSoup(self.driver.page_source, "html.parser")
            all_week_lst = self.driver.find_elements(By.CSS_SELECTOR, '.wb-status')
            if not all_week_lst:
                self.driver.get(home_link)
                continue

            incomplete_week_lst = [
                idx for idx, status in enumerate(soup.select('.wb-status > img')) if 'gray' in status['src']
            ]
            for idx in incomplete_week_lst:
                all_week_lst[idx].click()
                text = self.driver.find_elements(By.CSS_SELECTOR, '.wb-week')[idx].text
                week_num = int(re.search(r'\d+', text).group())
                link = f"https://lms.mju.ac.kr/ilos/st/course/online_list_form.acl?WEEK_NO={week_num}"
                dict_lecture_week_link[i].append(link)
                self.driver.back()

            self.driver.get(home_link)
        return dict_lecture_week_link, subject_name_lst

    def select_valid_lecture(self, dict_lecture_week_link, subject_name_lst):
        return [i for i, lst in enumerate(dict_lecture_week_link) if lst]