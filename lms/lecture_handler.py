from config.config import AppConfig
from lms.lecture_calculator import LectureCalculator
from lms.lecture_watcher import LectureWatcher
from tqdm import tqdm
import time

class LectureAttendanceHandler:
    def __init__(self, ID, PW, session,
                 driver_factory,
                 login_func):
        self.ID = ID
        self.PW = PW
        self.session = session
        self.driver_factory = driver_factory
        self.login_func = login_func

    def handle(self):
        mode = input("\n>> 전체 자동 출석(a) 또는 수동 선택(s) 중 하나를 입력하세요 [a/s]: ").strip().lower()

        if mode == 'a':
            self._auto_attendance()
        elif mode == 's':
            self._manual_attendance()
        else:
            print("❌ 잘못된 입력입니다. 'a' 또는 's' 중 하나를 선택해주세요.")

    def _auto_attendance(self):
        print("\n▶ 전체 강의 시간 계산 중...")
        driver = self.driver_factory.get_driver(AppConfig.USER_AGENT, 'head_less')
        driver.implicitly_wait(10)
        driver.get(AppConfig.BASE_URL)
        self.login_func(driver, self.ID, self.PW)

        calculator = LectureCalculator(driver)
        total_time, lecture_times = calculator.calculate_total_lecture_time(
            self.session.subject_list,
            self.session.dict_lecture_week_link
        )
        driver.quit()
        from lms.time_conversion import to_hhmmss
        print(f"\n▶ 총 강의 시간: {to_hhmmss(total_time)}")

        with tqdm(total=total_time, desc="전체 진행률", unit="sec") as pbar:
            for i in self.session.valid_lecture_idx:
                print(f"\n▶ 자동 출석 진행 중: {self.session.subject_name_lst[i]}")
                driver = self.driver_factory.get_driver(AppConfig.USER_AGENT, 'head_less')
                driver.implicitly_wait(10)
                driver.get(AppConfig.BASE_URL)
                self.login_func(driver, self.ID, self.PW)

                watcher = LectureWatcher(driver)
                watcher.taking_attendance(
                    i,
                    self.session.subject_list,
                    self.session.dict_lecture_week_link,
                    pbar
                )
                driver.quit()
                print(f"✅ {self.session.subject_name_lst[i]} 출석 완료\n")
                time.sleep(3)

    def _manual_attendance(self):
        try:
            select_option = int(input(">> 수강할 강의 번호를 선택하세요: "))
            if select_option not in self.session.valid_lecture_idx:
                raise ValueError

            print("\n▶ 선택한 강의 시간 계산 중...")
            driver = self.driver_factory.get_driver(AppConfig.USER_AGENT, 'head_less')
            driver.implicitly_wait(10)
            driver.get(AppConfig.BASE_URL)
            self.login_func(driver, self.ID, self.PW)

            calculator = LectureCalculator(driver)
            total_time, lecture_times = calculator.calculate_total_lecture_time(
                self.session.subject_list,
                self.session.dict_lecture_week_link
            )
            driver.quit()

            from lms.time_conversion import to_hhmmss
            subject_time = sum(lecture_times[select_option])
            print(f"\n▶ 선택한 강의 총 시간: {to_hhmmss(subject_time)}")
            print(f"\n▶ 선택한 강의 출석 진행 중: {self.session.subject_name_lst[select_option]}")

            driver = self.driver_factory.get_driver(AppConfig.USER_AGENT, 'head_less')
            driver.implicitly_wait(10)
            driver.get(AppConfig.BASE_URL)
            self.login_func(driver, self.ID, self.PW)

            watcher = LectureWatcher(driver)
            with tqdm(total=subject_time, desc="진행률", unit="sec") as pbar:
                watcher.taking_attendance(
                    select_option,
                    self.session.subject_list,
                    self.session.dict_lecture_week_link,
                    pbar
                )
            driver.quit()

            print(f"✅ {self.session.subject_name_lst[select_option]} 출석 완료\n")

        except ValueError:
            print("❌ 잘못된 번호입니다. 유효한 강의 번호를 선택하세요.")