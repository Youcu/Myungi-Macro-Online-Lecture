# Path: lms/login.py
from selenium.webdriver.common.by import By
from selenium.common.exceptions import UnexpectedAlertPresentException, NoAlertPresentException

def login(driver, ID, PW):
    try:
        driver.find_element(By.CSS_SELECTOR, ".header_login.login-btn-color").click()
        driver.find_element(By.CSS_SELECTOR, "#sso_btn").click()
        driver.find_element(By.CSS_SELECTOR, "#id").send_keys(ID)
        driver.find_element(By.CSS_SELECTOR, "#passwrd").send_keys(PW)
        driver.find_element(By.CSS_SELECTOR, "#loginButton").click()
        
        # 알림창 처리
        try:
            alert = driver.switch_to.alert
            alert_text = alert.text
            alert.accept()
            
            if "사용자 정보가 존재하지 않거나 비밀번호가 맞지 않습니다" in alert_text:
                print("\n❌ 로그인 실패: ID 또는 비밀번호가 올바르지 않습니다.")
            else:
                print(f"\n❌ 로그인 실패: {alert_text}")
            return None
        except NoAlertPresentException:
            # 알림창이 없으면 로그인 성공으로 간주
            driver.refresh()
            print("\n✅ 로그인 성공!")
            return driver.current_url

    except Exception as e:
        print(f"\n❌ 로그인 중 오류 발생: {str(e)}")
        return None