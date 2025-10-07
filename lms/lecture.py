# Path: lms/lecture.py
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
from selenium.common.exceptions import StaleElementReferenceException, UnexpectedAlertPresentException, InvalidSessionIdException, WebDriverException
from bs4 import BeautifulSoup
from lms.utils import lect_time_to_sec
from lms.time_conversion import to_sec, to_hhmmss
import time
import re
from tqdm import tqdm, trange

def get_subject_link_list(driver, subject_count):
    subjects = driver.find_elements(By.CSS_SELECTOR, ".sub_open")
    return [subject.get_attribute('onclick') for i, subject in enumerate(subjects, 1) if i <= subject_count]

def dict_lecture_subject_name_lst(driver, subject_list, home_link):
    dict_lecture_week_link = [[] for _ in range(len(subject_list))]
    subject_name_lst = []
    for i in tqdm(range(len(subject_list)), desc="🟠 Parsing Subject Name List"):
        driver.execute_script(subject_list[i])
        subject_name = driver.find_element(By.CSS_SELECTOR, '.welcome_subject').text
        subject_name_lst.append(subject_name)
        driver.find_element(By.CSS_SELECTOR, '#menu_lecture_weeks').click()

        soup = BeautifulSoup(driver.page_source, "html.parser")
        all_week_lst = driver.find_elements(By.CSS_SELECTOR, '.wb-status')
        if not all_week_lst:
            driver.get(home_link)
            continue
        incomplete_week_lst = [idx for idx, status in enumerate(soup.select('.wb-status > img')) if 'gray' in status['src']]
        for idx in incomplete_week_lst:
            # 매번 요소를 새로 찾아서 stale element 문제 방지
            try:
                current_week_elements = driver.find_elements(By.CSS_SELECTOR, '.wb-status')
                if idx < len(current_week_elements):
                    current_week_elements[idx].click()
                    time.sleep(1)  # 페이지 로딩 대기
                    
                    # 주차 정보도 새로 찾기
                    week_elements = driver.find_elements(By.CSS_SELECTOR, '.wb-week')
                    if idx < len(week_elements):
                        text = week_elements[idx].text
                        week_num = int(re.search(r'\d+', text).group())
                        link = f"https://lms.mju.ac.kr/ilos/st/course/online_list_form.acl?WEEK_NO={week_num}"
                        dict_lecture_week_link[i].append(link)
                        driver.back()
                        time.sleep(1)  # 뒤로가기 후 페이지 로딩 대기
                    else:
                        print(f"주차 정보를 찾을 수 없습니다. 인덱스: {idx}")
                        driver.back()
                        time.sleep(1)
                else:
                    print(f"주차 요소를 찾을 수 없습니다. 인덱스: {idx}")
            except Exception as e:
                print(f"주차 {idx} 처리 중 오류 발생: {e}")
                try:
                    driver.back()
                    time.sleep(1)
                except:
                    pass

        driver.get(home_link)
    return dict_lecture_week_link, subject_name_lst

def calculate_total_lecture_time(driver, subject_list, dict_lecture_week_link):
    total_time = 0
    lecture_times = []
    
    for subject_idx in range(len(subject_list)):
        driver.execute_script(subject_list[subject_idx])
        subject_times = []
        
        for lecture in dict_lecture_week_link[subject_idx]:
            driver.get(lecture)
            lect_items = driver.find_elements(By.CSS_SELECTOR, '.site-mouseover-color')
            per_texts = driver.find_elements(By.ID, 'per_text')
            time_divs = []
            
            for per in per_texts:
                try:
                    sibs = per.find_elements(By.XPATH, "following-sibling::div")
                    found = None
                    for sib in sibs:
                        if '/' in sib.text:
                            found = sib
                            break
                    time_divs.append(found)
                except:
                    time_divs.append(None)

            for idx, time_div in enumerate(time_divs):
                try:
                    if time_div and '/' in time_div.text:
                        time_str = time_div.text.replace(' ', '')
                        watched, total = time_str.split('/')
                        watched_sec = to_sec(watched)
                        total_sec = to_sec(total)
                        remain_sec = max(total_sec - watched_sec, 0)
                        subject_times.append(remain_sec)
                    else:
                        raise ValueError(f"시간 정보 div에 '/'가 없음: {time_div.text if time_div else 'None'}")
                except Exception as e:
                    print(f"강의 {idx+1}: 남은 시간 파싱 실패, 전체 시간 사용: {e}")
                    t = driver.find_elements(By.CSS_SELECTOR, "div[style='float: left;margin-left: 7px;margin-top:3px;']")[idx].text.strip()
                    total_sec = lect_time_to_sec(t, 'end')
                    subject_times.append(total_sec)
        
        lecture_times.append(subject_times)
        total_time += sum(subject_times)
        driver.get("https://lms.mju.ac.kr/ilos/main/main_form.acl")
    
    return total_time, lecture_times

def taking_attendance(driver, select_option, subject_list, dict_lecture_week_link, pbar=None):
    driver.execute_script(subject_list[select_option])
    for lecture in dict_lecture_week_link[select_option]:
        driver.get(lecture)
        lect_items = driver.find_elements(By.CSS_SELECTOR, '.site-mouseover-color')
        per_texts = driver.find_elements(By.ID, 'per_text')
        time_divs = []
        for per in per_texts:
            try:
                sibs = per.find_elements(By.XPATH, "following-sibling::div")
                found = None
                for sib in sibs:
                    if '/' in sib.text:
                        found = sib
                        break
                time_divs.append(found)
            except:
                time_divs.append(None)

        lect_time = []
        for idx, time_div in enumerate(time_divs):
            try:
                if time_div and '/' in time_div.text:
                    time_str = time_div.text.replace(' ', '')
                    watched, total = time_str.split('/')
                    watched_sec = to_sec(watched)
                    total_sec = to_sec(total)
                    remain_sec = max(total_sec - watched_sec, 0)
                    lect_time.append(remain_sec)
                    # print(f"강의 {idx+1}: 남은 시간 {remain_sec}초 ({to_hhmmss(remain_sec)})")
                else:
                    raise ValueError(f"시간 정보 div에 '/'가 없음: {time_div.text if time_div else 'None'}")
            except Exception as e:
                print(f"강의 {idx+1}: 남은 시간 파싱 실패, 전체 시간 사용: {e}")
                t = driver.find_elements(By.CSS_SELECTOR, "div[style='float: left;margin-left: 7px;margin-top:3px;']")[idx].text.strip()
                total_sec = lect_time_to_sec(t, 'end')
                lect_time.append(total_sec)

        for i in range(len(lect_items)): 
            lect_items = driver.find_elements(By.CSS_SELECTOR, '.site-mouseover-color')
            try:
                lect_items[i].click()
                time.sleep(5)
                
                # 다른 기기 알림 처리
                try:
                    alert = driver.switch_to.alert
                    if alert.text:
                        print(alert.text)
                        alert.accept()  # "연결을 해제하고 시청 하시겠습니까?" 알림 수락
                        print("-> 자동 수락 처리 완료")
                        time.sleep(2)  # 알림 처리 후 잠시 대기
                except:
                    pass  # 알림이 없는 경우 무시
                
                try:
                    ActionChains(driver).send_keys(Keys.SPACE).perform()
                except UnexpectedAlertPresentException as e:
                    print(f"알림 발생: {e}")
                    try:
                        driver.switch_to.alert.accept()
                        time.sleep(2)
                        ActionChains(driver).send_keys(Keys.SPACE).perform()
                    except:
                        pass
                
                if int(lect_time[i]) > 0:
                    watch_time = int(lect_time[i]) + 60
                    print("만에 하나의 사태를 위해 강의시간 + 1분 추가하였음")
                    print(f"-> 남은 강의 시간: {watch_time}초 ({to_hhmmss(watch_time)})")
                    
                    # 실제 시간에 맞춰 정확한 대기
                    pbar_watch = tqdm(total=watch_time, desc=f"강의 {i+1} 시청 중", unit="sec", leave=False)
                    start_time = time.time()
                    
                    try:
                        while True:
                            elapsed_time = time.time() - start_time
                            if elapsed_time >= watch_time:
                                break
                            
                            # 남은 시간만큼 대기 (최소 0.1초, 최대 1초)
                            remaining_time = watch_time - elapsed_time
                            sleep_time = min(max(remaining_time, 0.1), 1.0)
                            time.sleep(sleep_time)
                            
                            # 진행률 업데이트 (실제 경과 시간 기준)
                            current_elapsed = int(time.time() - start_time)
                            pbar_watch.n = current_elapsed
                            pbar_watch.refresh()
                            
                            if pbar:
                                pbar.update(1)
                        
                        pbar_watch.close()
                    except (InvalidSessionIdException, WebDriverException) as e:
                        pbar_watch.close()
                        print(f"강의 시청 중 브라우저 세션이 끊어졌습니다: {e}")
                        print("프로그램을 종료합니다.")
                        return
                else:
                    print(f"강의 {i+1}: 이미 완료된 강의입니다. 다음으로 넘어갑니다.")
                
                try:
                    driver.find_element(By.CSS_SELECTOR, "#exit_off").click()
                    try:
                        driver.switch_to.alert.accept()
                    except:
                        pass
                except (InvalidSessionIdException, WebDriverException) as e:
                    print(f"브라우저 세션이 끊어졌습니다: {e}")
                    print("프로그램을 종료합니다.")
                    return
            except StaleElementReferenceException:
                print("StaleElementReferenceException 발생, 요소를 재조회합니다.")
                continue
            except (InvalidSessionIdException, WebDriverException) as e:
                print(f"브라우저 세션이 끊어졌습니다: {e}")
                print("프로그램을 종료합니다.")
                return

def select_valid_lecture(dict_lecture_week_link, subject_name_lst):
    valid_lecture_idx = [i for i, lst in enumerate(dict_lecture_week_link) if lst]
    if valid_lecture_idx:
        print("\n\n<< Incomplete Online Lecture List >>\n")
    for i in valid_lecture_idx:
        print(f"   {i}. {subject_name_lst[i]}")
    
    return valid_lecture_idx