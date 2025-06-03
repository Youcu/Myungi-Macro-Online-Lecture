from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
from selenium.common.exceptions import StaleElementReferenceException, UnexpectedAlertPresentException
from tqdm import trange
from time import sleep
from lms.utils import lect_time_to_sec
from lms.time_conversion import to_sec, to_hhmmss

class LectureWatcher:
    def __init__(self, driver):
        self.driver = driver

    def taking_attendance(self, select_option, subject_list, dict_lecture_week_link, pbar=None):
        self.driver.execute_script(subject_list[select_option])

        for lecture in dict_lecture_week_link[select_option]:
            self.driver.get(lecture)
            lect_items = self.driver.find_elements(By.CSS_SELECTOR, '.site-mouseover-color')
            per_texts = self.driver.find_elements(By.ID, 'per_text')
            time_divs = []

            for per in per_texts:
                try:
                    sibs = per.find_elements(By.XPATH, "following-sibling::div")
                    found = next((sib for sib in sibs if '/' in sib.text), None)
                    time_divs.append(found)
                except:
                    time_divs.append(None)

            lect_time = []
            for idx, time_div in enumerate(time_divs):
                try:
                    if time_div and '/' in time_div.text:
                        watched, total = time_div.text.replace(' ', '').split('/')
                        remain_sec = max(to_sec(total) - to_sec(watched), 0)
                        lect_time.append(remain_sec)
                    else:
                        raise ValueError()
                except:
                    t = self.driver.find_elements(
                        By.CSS_SELECTOR,
                        "div[style='float: left;margin-left: 7px;margin-top:3px;']"
                    )[idx].text.strip()
                    total_sec = lect_time_to_sec(t, 'end')
                    lect_time.append(total_sec)

            for i in range(len(lect_items)):
                lect_items = self.driver.find_elements(By.CSS_SELECTOR, '.site-mouseover-color')
                try:
                    lect_items[i].click()
                    sleep(5)

                    try:
                        alert = self.driver.switch_to.alert
                        if alert.text:
                            print(alert.text)
                            alert.accept()
                            print("-> 자동 수락 처리 완료")
                            sleep(2)
                    except:
                        pass

                    try:
                        ActionChains(self.driver).send_keys(Keys.SPACE).perform()
                    except UnexpectedAlertPresentException:
                        try:
                            self.driver.switch_to.alert.accept()
                            sleep(2)
                            ActionChains(self.driver).send_keys(Keys.SPACE).perform()
                        except:
                            pass

                    if int(lect_time[i]) > 0:
                        watch_time = int(lect_time[i]) + 60
                        print("만에 하나의 사태를 위해 강의시간 + 1분 추가하였음")
                        print(f"-> 남은 강의 시간: {watch_time}초 ({to_hhmmss(watch_time)})")
                        for _ in trange(watch_time, desc=f"강의 {i+1} 시청 중", unit="sec", leave=False):
                            sleep(1)
                            if pbar:
                                pbar.update(1)
                    else:
                        print(f"강의 {i+1}: 이미 완료된 강의입니다. 다음으로 넘어갑니다.")

                    self.driver.find_element(By.CSS_SELECTOR, "#exit_off").click()
                    try:
                        self.driver.switch_to.alert.accept()
                    except:
                        pass
                except StaleElementReferenceException:
                    print("StaleElementReferenceException 발생, 요소를 재조회합니다.")
                    continue