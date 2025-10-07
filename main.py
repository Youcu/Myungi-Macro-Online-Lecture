from config.login_info_loader import load_credentials
from lms.driver import get_driver
from lms.login import login
from lms.lecture import (
    get_subject_link_list,
    dict_lecture_subject_name_lst,
    select_valid_lecture
)

from lms.lecture_handler import handle_attendance
import time
import subprocess
import platform
import atexit

##### Variables #####
user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
base_url = "https://lms.mju.ac.kr/ilos/main/main_form.acl"

# Caffeinate process for preventing system sleep
caffeinate_process = None

def start_caffeinate():
    """시스템 절전 방지를 위한 caffeinate 시작"""
    global caffeinate_process
    if platform.system() == "Darwin":  # macOS
        try:
            caffeinate_process = subprocess.Popen(['caffeinate', '-dimsu'])
            print("🟢 시스템 절전 방지 활성화 (caffeinate)")
        except Exception as e:
            print(f"⚠️ caffeinate 시작 실패: {e}")

def stop_caffeinate():
    """caffeinate 프로세스 종료"""
    global caffeinate_process
    if caffeinate_process:
        try:
            caffeinate_process.terminate()
            caffeinate_process.wait()
            print("🔴 시스템 절전 방지 해제")
        except Exception as e:
            print(f"⚠️ caffeinate 종료 실패: {e}")

# 프로그램 종료 시 자동으로 caffeinate 해제
atexit.register(stop_caffeinate)

##### Main Execution #####
if __name__ == "__main__":
    # 시스템 절전 방지 시작
    start_caffeinate()
    
    ID, PW = load_credentials()
    
    try:
        subject_count = int(input("전공 과목 수 입력 : "))
    except ValueError:
        print("\n❌ 숫자만 입력해주세요.")
        stop_caffeinate()
        exit(1)

    # Setup driver for scanning incomplete lectures
    driver = get_driver(user_agent, 'head_less')
    driver.implicitly_wait(10)
    driver.get(base_url)
    home_link = login(driver, ID, PW)
    
    if home_link is None:
        print("\n프로그램을 종료합니다.")
        driver.quit()
        stop_caffeinate()
        exit(1)

    subject_list = get_subject_link_list(driver, subject_count)
    dict_lecture_week_link, subject_name_lst = dict_lecture_subject_name_lst(driver, subject_list, home_link)
    valid_lecture_idx = select_valid_lecture(dict_lecture_week_link, subject_name_lst)

    driver.quit()

    # Setup driver for watching lectures
    if not valid_lecture_idx:
        print("\n✅ 모든 강의가 수강 완료되었습니다.")
    else:
        print("")
        handle_attendance(ID, PW, subject_list, subject_name_lst, dict_lecture_week_link, valid_lecture_idx)
        print("강의 페이지 이동, 렌더링에 따른 추가 시간값 적용 중 ...")
        time.sleep(5)
    print("\nComplete!\n")