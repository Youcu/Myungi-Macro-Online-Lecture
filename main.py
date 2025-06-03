from config.login_info_loader import CredentialLoader
from lms.driver_factory import DriverFactory
from lms.login import login
from lms.lecture_parser import LectureParser
from lms.lecture_handler import LectureAttendanceHandler
from lms.session import LectureSession
from config.config import AppConfig
import time

if __name__ == "__main__":
    ID, PW = CredentialLoader.load_credentials()

    try:
        subject_count = int(input("전공 과목 수 입력 : "))
    except ValueError:
        print("\n❌ 숫자만 입력해주세요.")
        exit(1)

    # 강의 목록 준비
    driver = DriverFactory.get_driver(AppConfig.USER_AGENT, 'head_less')
    driver.implicitly_wait(10)
    driver.get(AppConfig.BASE_URL)
    home_link = login(driver, ID, PW)

    if home_link is None:
        print("\n프로그램을 종료합니다.")
        driver.quit()
        exit(1)

    parser = LectureParser(driver)
    subject_list = parser.get_subject_link_list(subject_count)
    dict_lecture_week_link, subject_name_lst = parser.dict_lecture_subject_name_lst(subject_list, home_link)
    valid_lecture_idx = parser.select_valid_lecture(dict_lecture_week_link, subject_name_lst)
    driver.quit()

    session = LectureSession(subject_list, subject_name_lst, dict_lecture_week_link, valid_lecture_idx)

    if session.is_empty():
        print("\n✅ 모든 강의가 수강 완료되었습니다.")
    else:
        session.print_valid_lectures()
        handler = LectureAttendanceHandler(
            ID, PW, session,
            driver_factory=DriverFactory,
            login_func=login
        )
        handler.handle()
        print("강의 페이지 이동, 렌더링에 따른 추가 시간값 적용 중 ...")
        time.sleep(5)

    print("\nComplete!\n")