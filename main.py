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

##### Variables #####
user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
base_url = "https://lms.mju.ac.kr/ilos/main/main_form.acl"

##### Main Execution #####
if __name__ == "__main__":
    ID, PW = load_credentials()
    
    try:
        subject_count = int(input("전공 과목 수 입력 : "))
    except ValueError:
        print("\n❌ 숫자만 입력해주세요.")
        exit(1)

    # Setup driver for scanning incomplete lectures
    driver = get_driver(user_agent, 'head_less')
    driver.implicitly_wait(10)
    driver.get(base_url)
    home_link = login(driver, ID, PW)
    
    if home_link is None:
        print("\n프로그램을 종료합니다.")
        driver.quit()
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