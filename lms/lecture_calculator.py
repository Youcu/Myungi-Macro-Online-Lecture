from selenium.webdriver.common.by import By
from lms.utils import lect_time_to_sec
from lms.time_conversion import to_sec

class LectureCalculator:
    def __init__(self, driver):
        self.driver = driver

    def calculate_total_lecture_time(self, subject_list, dict_lecture_week_link):
        total_time = 0
        lecture_times = []

        for subject_idx in range(len(subject_list)):
            self.driver.execute_script(subject_list[subject_idx])
            subject_times = []

            for lecture in dict_lecture_week_link[subject_idx]:
                self.driver.get(lecture)
                per_texts = self.driver.find_elements(By.ID, 'per_text')
                time_divs = []

                for per in per_texts:
                    try:
                        sibs = per.find_elements(By.XPATH, "following-sibling::div")
                        found = next((sib for sib in sibs if '/' in sib.text), None)
                        time_divs.append(found)
                    except:
                        time_divs.append(None)

                for idx, time_div in enumerate(time_divs):
                    try:
                        if time_div and '/' in time_div.text:
                            time_str = time_div.text.replace(' ', '')
                            watched, total = time_str.split('/')
                            remain_sec = max(to_sec(total) - to_sec(watched), 0)
                            subject_times.append(remain_sec)
                        else:
                            raise ValueError()
                    except:
                        t = self.driver.find_elements(
                            By.CSS_SELECTOR,
                            "div[style='float: left;margin-left: 7px;margin-top:3px;']"
                        )[idx].text.strip()
                        total_sec = lect_time_to_sec(t, 'end')
                        subject_times.append(total_sec)

            lecture_times.append(subject_times)
            total_time += sum(subject_times) + (len(subject_times) * 60)
            self.driver.get("https://lms.mju.ac.kr/ilos/main/main_form.acl")

        return total_time, lecture_times