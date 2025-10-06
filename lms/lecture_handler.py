# Path: lms/lecture_handler.py
from lms.lecture import taking_attendance, calculate_total_lecture_time
from lms.login import login
from lms.driver import get_driver
from lms.time_conversion import to_hhmmss
import time
from tqdm import tqdm

BASE_URL = "https://lms.mju.ac.kr/ilos/main/main_form.acl"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"

def handle_attendance(ID, PW, subject_list, subject_name_lst, dict_lecture_week_link, valid_lecture_idx):
    mode = input(">> 전체 자동 출석(a) 또는 수동 선택(s) 중 하나를 입력하세요 [a/s]: ").strip().lower()

    if mode == 'a':
        # Calculate total time first
        print("\n▶ 전체 강의 시간 계산 중...")
        driver = get_driver(USER_AGENT, 'head_less')
        driver.implicitly_wait(10)
        driver.get(BASE_URL)
        login(driver, ID, PW)
        total_time, lecture_times = calculate_total_lecture_time(driver, subject_list, dict_lecture_week_link)
        driver.quit()
        
        print(f"\n▶ 총 강의 시간: {to_hhmmss(total_time)}")
        
        # Create progress bar for total progress
        with tqdm(total=total_time, desc="전체 진행률", unit="sec") as pbar:
            for i in valid_lecture_idx:
                print(f"\n▶ 자동 출석 진행 중: {subject_name_lst[i]}")

                driver = get_driver(USER_AGENT, 'head_less')
                driver.implicitly_wait(10)
                driver.get(BASE_URL)
                login(driver, ID, PW)

                taking_attendance(driver, i, subject_list, dict_lecture_week_link, pbar)
                driver.quit()

                print(f"✅ {subject_name_lst[i]} 출석 완료\n")
                time.sleep(3)

        print("\n전체 강의 출석 완료\n")

    elif mode == 's':
        try:
            select_option = int(input(">> 수강할 강의 번호를 선택하세요: "))
            if select_option not in valid_lecture_idx:
                raise ValueError

            # Calculate time for selected subject
            print("\n▶ 선택한 강의 시간 계산 중...")
            driver = get_driver(USER_AGENT, 'head_less')
            driver.implicitly_wait(10)
            driver.get(BASE_URL)
            login(driver, ID, PW)
            total_time, lecture_times = calculate_total_lecture_time(driver, subject_list, dict_lecture_week_link)
            driver.quit()
            
            subject_time = sum(lecture_times[select_option])
            print(f"\n▶ 선택한 강의 총 시간: {to_hhmmss(subject_time)}")
            
            print(f"\n▶ 선택한 강의 출석 진행 중: {subject_name_lst[select_option]}")

            driver = get_driver(USER_AGENT, 'head_less')
            driver.implicitly_wait(10)
            driver.get(BASE_URL)
            login(driver, ID, PW)

            with tqdm(total=subject_time, desc="진행률", unit="sec") as pbar:
                taking_attendance(driver, select_option, subject_list, dict_lecture_week_link, pbar)
            driver.quit()

            print(f"✅ {subject_name_lst[select_option]} 출석 완료\n")

        except ValueError:
            print("❌ 잘못된 번호입니다. 유효한 강의 번호를 선택하세요.")
            exit(1)
    else:
        print("❌ 잘못된 입력입니다. 'a' 또는 's' 중 하나를 선택해주세요.")
        exit(1)