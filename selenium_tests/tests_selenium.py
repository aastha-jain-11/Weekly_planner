from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import UnexpectedAlertPresentException
import time
import random
import string

BASE_URL = "http://127.0.0.1:5000"


def random_string(n=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=n))


def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument('--headless')  # uncomment for headless execution
    return webdriver.Chrome(options=options)


def wait_for_page_ready(driver, timeout=30):
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script('return document.readyState') == 'complete'
    )


def safe_add_task(driver, wait, day_index, task_title):
    day_card = wait.until(EC.presence_of_element_located((By.XPATH, f"(//div[contains(@class,'day-card')])[{day_index}]")))
    input_el = day_card.find_element(By.CSS_SELECTOR, ".task-input")
    input_el.clear()
    driver.execute_script("arguments[0].value = '';", input_el)
    driver.execute_script("arguments[0].value = arguments[1];", input_el, task_title)

    current_value = input_el.get_attribute('value')
    if current_value.strip() != task_title:
        raise AssertionError(f"Expected title '{task_title}', but input contains '{current_value}'")

    day_card.find_element(By.CSS_SELECTOR, ".btn-add-task").click()
    _slowed_action(3)
    wait_for_page_ready(driver)

    # handle any unexpected alert from JS validation
    try:
        alert = driver.switch_to.alert
        msg = alert.text
        alert.accept()
        raise AssertionError(f"Unexpected alert during add task: {msg}")
    except UnexpectedAlertPresentException as ex:
        # Selenium may raise this if we attempt action while an alert is open
        raise
    except Exception:
        pass

    return


def _slowed_action(seconds=2):
    # Slow down test execution for more observable behavior
    time.sleep(seconds)


def test_login_valid_credentials():
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"

    try:
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)

        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        _slowed_action(1)

        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()

        wait.until(EC.url_contains("/dashboard"))
        print("Valid login test passed")
        _slowed_action(5)

    except Exception as exc:
        print("Valid login test failed:", exc)
        raise

    finally:
        driver.quit()


def test_login_invalid_credentials():
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "wronguser"
    password = "wrongpassword"

    try:
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)

        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        _slowed_action(1)

        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()

        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error-message")))
        print("Invalid login test passed")
        _slowed_action(2)

    except Exception as exc:
        print("Invalid login test failed:", exc)
        raise

    finally:
        driver.quit()


def test_register_login_task_scenarios():
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "test_" + random_string(6)
    password = "Data123!"

    try:
        # 1. Register new user
        driver.get(f"{BASE_URL}/register")
        _slowed_action(2)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        _slowed_action(2)
        driver.find_element(By.ID, "password").send_keys(password)
        _slowed_action(2)
        driver.find_element(By.ID, "confirm_password").send_keys(password)
        _slowed_action(2)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        _slowed_action(2)

        # 2. Login with valid credentials
        wait.until(EC.url_contains("/login"))
        _slowed_action(2)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        _slowed_action(2)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))

        # 4. Add 1 task and complete it
        first_task_title = "Task1_" + random_string(4)
        first_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".day-card:first-child .task-input")))
        first_input.send_keys(first_task_title)
        _slowed_action(2)
        driver.find_element(By.CSS_SELECTOR, ".day-card:first-child .btn-add-task").click()
        added_task = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{first_task_title}')]]")))
        assert first_task_title in added_task.text
        checkbox1 = added_task.find_element(By.CSS_SELECTOR, ".task-checkbox")
        _slowed_action(2)
        checkbox1.click()
        _slowed_action(2)
        assert "completed" in added_task.get_attribute("class")

        # 5. Add 3 tasks on different days and complete any one
        titles = []
        for i in range(3):
            task_title = f"MultiDay_{i}_" + random_string(4)
            titles.append(task_title)

            # Find the specific day card each loop, not reusing stale element references
            day_card = wait.until(EC.presence_of_element_located((By.XPATH, f"(//div[contains(@class,'day-card')])[{i+1}]")))
            input_el = day_card.find_element(By.CSS_SELECTOR, ".task-input")
            input_el.clear()
            input_el.send_keys(task_title)
            day_card.find_element(By.CSS_SELECTOR, ".btn-add-task").click()
            _slowed_action(2)

            task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"(//div[contains(@class,'day-card')])[{i+1}]//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
            assert task_title in task_el.text

        # complete any one (choose second)
        second_task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"(//div[contains(@class,'day-card')])[2]//div[contains(@class,'task-item') and .//p[contains(., '{titles[1]}')]]")))
        second_task_el.find_element(By.CSS_SELECTOR, ".task-checkbox").click()
        _slowed_action(2)
        assert "completed" in second_task_el.get_attribute("class")

        # logout
        driver.find_element(By.LINK_TEXT, "Logout").click()
        wait.until(EC.url_contains("/login"))
        print("Registration + valid login + task flows passed.")

    except Exception as exc:
        print("Combined flow failed:", exc)
        raise

    finally:
        driver.quit()


def test_task_priority_levels():
    """Test creating tasks with different priority levels (High, Medium, Low)"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"
    priorities = ["high", "medium", "low"]

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Create tasks with different priorities
        for idx, priority in enumerate(priorities):
            task_title = f"Priority_{priority.upper()}_" + random_string(4)
            
            # Add task safely
            safe_add_task(driver, wait, 1, task_title)

            # Wait for the task element to appear after page reload
            task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
            _slowed_action(1)

            # Click edit button on the newly added task
            edit_btn = task_el.find_element(By.CSS_SELECTOR, ".task-edit")
            edit_btn.click()
            _slowed_action(1)

            # Set priority in modal
            priority_dropdown = wait.until(EC.presence_of_element_located((By.ID, "editPriority")))
            priority_dropdown.find_element(By.CSS_SELECTOR, f"option[value='{priority}']").click()
            _slowed_action(0.5)

            # Save changes
            save_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Save Changes')]")
            save_btn.click()
            wait.until(EC.invisibility_of_element_located((By.ID, "editModal")))
            _slowed_action(3)  # Wait for page reload
            wait_for_page_ready(driver)

            # Verify priority badge is displayed after page reload
            task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
            priority_badge = task_el.find_element(By.CSS_SELECTOR, f".priority-badge.priority-{priority}")
            assert priority_badge is not None
            print(f"✓ Priority {priority} test passed")
            _slowed_action(1)

        print("All priority level tests passed")

    except Exception as exc:
        print("Priority level test failed:", exc)
        raise

    finally:
        driver.quit()


def test_task_categories():
    """Test creating tasks with different categories (Personal, Work, Health, Finance, Other)"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"
    categories = ["personal", "work", "health", "finance", "other"]

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Create tasks with different categories
        for idx, category in enumerate(categories):
            task_title = f"Category_{category.capitalize()}_" + random_string(4)
            
            # Add task safely to Wednesday (day index 3)
            safe_add_task(driver, wait, 3, task_title)

            # Find the task and click edit after page reload
            task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
            _slowed_action(1)
            
            edit_btn = task_el.find_element(By.CSS_SELECTOR, ".task-edit")
            edit_btn.click()
            _slowed_action(1)

            # Set category in modal
            category_dropdown = wait.until(EC.presence_of_element_located((By.ID, "editCategory")))
            category_dropdown.find_element(By.CSS_SELECTOR, f"option[value='{category}']").click()
            _slowed_action(0.5)

            # Save changes
            save_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Save Changes')]")
            save_btn.click()
            wait.until(EC.invisibility_of_element_located((By.ID, "editModal")))
            _slowed_action(3)  # Wait for page reload
            wait_for_page_ready(driver)

            # Verify category badge is displayed after reload
            task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
            category_badge = task_el.find_element(By.XPATH, f".//span[contains(@class,'category-badge') and contains(text(), '{category}')]")
            assert category_badge is not None
            print(f"✓ Category {category} test passed")
            _slowed_action(1)

        print("All category tests passed")

    except Exception as exc:
        print("Category test failed:", exc)
        raise

    finally:
        driver.quit()


def test_task_editing_full_workflow():
    """Test editing a task with all fields (title, description, priority, category, notes, estimated time)"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Create a task on Wednesday (day index 3)
        task_title = "EditTest_" + random_string(6)
        safe_add_task(driver, wait, 3, task_title)

        # Find the task and click edit after page reload
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
        edit_btn = task_el.find_element(By.CSS_SELECTOR, ".task-edit")
        edit_btn.click()
        _slowed_action(1)

        # Fill in all edit form fields
        wait.until(EC.presence_of_element_located((By.ID, "editModal")))
        
        new_title = "Updated_" + task_title
        title_field = driver.find_element(By.ID, "editTitle")
        title_field.clear()
        title_field.send_keys(new_title)
        _slowed_action(0.5)

        description_field = driver.find_element(By.ID, "editDescription")
        description_field.send_keys("This is a test description")
        _slowed_action(0.5)

        priority_dropdown = driver.find_element(By.ID, "editPriority")
        priority_dropdown.find_element(By.CSS_SELECTOR, "option[value='high']").click()
        _slowed_action(0.5)

        category_dropdown = driver.find_element(By.ID, "editCategory")
        category_dropdown.find_element(By.CSS_SELECTOR, "option[value='work']").click()
        _slowed_action(0.5)

        notes_field = driver.find_element(By.ID, "editNotes")
        notes_field.send_keys("Important notes for this task")
        _slowed_action(0.5)

        time_field = driver.find_element(By.ID, "editTime")
        time_field.clear()
        time_field.send_keys("90")
        _slowed_action(0.5)

        # Save changes
        save_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Save Changes')]")
        save_btn.click()
        wait.until(EC.invisibility_of_element_located((By.ID, "editModal")))
        _slowed_action(3)  # Wait for page reload
        wait_for_page_ready(driver)

        # Verify all changes were applied after page reload
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{new_title}')]]")))
        
        # Check title was updated
        assert new_title in task_el.text
        print("✓ Title update verified")

        # Check priority badge
        priority_badge = task_el.find_element(By.CSS_SELECTOR, ".priority-badge.priority-high")
        assert priority_badge is not None
        print("✓ Priority update verified")

        # Check category badge
        category_badge = task_el.find_element(By.XPATH, ".//span[contains(@class,'category-badge') and contains(text(), 'work')]")
        assert category_badge is not None
        print("✓ Category update verified")

        # Check notes indicator
        notes_indicator = task_el.find_element(By.CSS_SELECTOR, ".notes-indicator")
        assert notes_indicator is not None
        print("✓ Notes indicator present")

        print("All task editing tests passed")

    except Exception as exc:
        print("Task editing test failed:", exc)
        raise

    finally:
        driver.quit()


def test_edit_modal_cancel():
    """Test that cancel button closes the edit modal without saving changes"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Create a task
        task_title = "CancelTest_" + random_string(6)
        day_card = wait.until(EC.presence_of_element_located((By.XPATH, "(//div[contains(@class,'day-card')])[1]")))
        input_el = day_card.find_element(By.CSS_SELECTOR, ".task-input")
        input_el.clear()
        input_el.send_keys(task_title)
        _slowed_action(1)
        
        day_card.find_element(By.CSS_SELECTOR, ".btn-add-task").click()
        _slowed_action(3)  # Wait for page reload

        # Find the task and click edit after page reload
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
        original_priority = task_el.get_attribute("data-priority")
        
        edit_btn = task_el.find_element(By.CSS_SELECTOR, ".task-edit")
        edit_btn.click()
        _slowed_action(1)

        # Try to change priority
        wait.until(EC.presence_of_element_located((By.ID, "editModal")))
        priority_dropdown = driver.find_element(By.ID, "editPriority")
        priority_dropdown.find_element(By.CSS_SELECTOR, "option[value='high']").click()
        _slowed_action(1)

        # Click cancel
        cancel_btn = driver.find_element(By.ID, "cancelEdit")
        cancel_btn.click()
        wait.until(EC.invisibility_of_element_located((By.ID, "editModal")))
        _slowed_action(3)  # Wait for any page updates
        wait_for_page_ready(driver)

        # Verify priority was not changed
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
        current_priority = task_el.get_attribute("data-priority")
        assert current_priority == original_priority
        print("✓ Cancel button successfully prevents changes")
        print("Edit modal cancel test passed")

    except Exception as exc:
        print("Edit modal cancel test failed:", exc)
        raise

    finally:
        driver.quit()


def test_dark_mode_toggle():
    """Test toggling dark mode on/off and verify UI changes"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Check initial theme state
        body = driver.find_element(By.TAG_NAME, "body")
        initial_classes = body.get_attribute("class")
        print(f"✓ Initial theme: {initial_classes if 'dark-mode' in initial_classes else 'light'}")

        # Find and click theme toggle button
        theme_toggle = wait.until(EC.presence_of_element_located((By.ID, "themeToggle")))
        initial_icon = theme_toggle.text
        print(f"✓ Initial icon: {initial_icon}")

        # Click to toggle to dark mode
        theme_toggle.click()
        _slowed_action(1)

        # Verify dark mode is applied
        body = driver.find_element(By.TAG_NAME, "body")
        assert "dark-mode" in body.get_attribute("class")
        print("✓ Dark mode enabled")

        # Check icon changed
        theme_toggle = driver.find_element(By.ID, "themeToggle")
        dark_icon = theme_toggle.text
        assert dark_icon != initial_icon
        print(f"✓ Icon changed to: {dark_icon}")

        _slowed_action(2)

        # Click to toggle back to light mode
        theme_toggle.click()
        _slowed_action(1)

        # Verify light mode is restored
        body = driver.find_element(By.TAG_NAME, "body")
        assert "dark-mode" not in body.get_attribute("class")
        print("✓ Light mode restored")

        # Check icon changed back
        theme_toggle = driver.find_element(By.ID, "themeToggle")
        light_icon = theme_toggle.text
        assert light_icon == initial_icon
        print(f"✓ Icon changed back to: {light_icon}")

        print("Dark mode toggle test passed")

    except Exception as exc:
        print("Dark mode test failed:", exc)
        raise

    finally:
        driver.quit()


def test_task_priority_and_category_together():
    """Test creating a task with both priority and category set"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 15)

    username = "aastha"
    password = "aastha"

    try:
        # Login
        driver.get(f"{BASE_URL}/login")
        _slowed_action(1)
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        wait.until(EC.url_contains("/dashboard"))
        _slowed_action(2)

        # Create a task
        task_title = "Combined_" + random_string(6)
        day_card = wait.until(EC.presence_of_element_located((By.XPATH, "(//div[contains(@class,'day-card')])[1]")))
        input_el = day_card.find_element(By.CSS_SELECTOR, ".task-input")
        input_el.clear()
        input_el.send_keys(task_title)
        _slowed_action(1)
        
        day_card.find_element(By.CSS_SELECTOR, ".btn-add-task").click()
        _slowed_action(3)  # Wait for page reload

        # Find the task and click edit after page reload
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
        edit_btn = task_el.find_element(By.CSS_SELECTOR, ".task-edit")
        edit_btn.click()
        _slowed_action(1)

        # Set both priority and category
        wait.until(EC.presence_of_element_located((By.ID, "editModal")))
        
        priority_dropdown = driver.find_element(By.ID, "editPriority")
        priority_dropdown.find_element(By.CSS_SELECTOR, "option[value='high']").click()
        _slowed_action(0.5)

        category_dropdown = driver.find_element(By.ID, "editCategory")
        category_dropdown.find_element(By.CSS_SELECTOR, "option[value='work']").click()
        _slowed_action(0.5)

        # Save changes
        save_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Save Changes')]")
        save_btn.click()
        wait.until(EC.invisibility_of_element_located((By.ID, "editModal")))
        _slowed_action(3)  # Wait for page reload

        # Verify both priority and category are displayed after reload
        task_el = wait.until(EC.presence_of_element_located((By.XPATH, f"//div[contains(@class,'task-item') and .//p[contains(., '{task_title}')]]")))
        
        priority_badge = task_el.find_element(By.CSS_SELECTOR, ".priority-badge.priority-high")
        assert priority_badge is not None
        print("✓ Priority badge verified")

        category_badge = task_el.find_element(By.XPATH, ".//span[contains(@class,'category-badge') and contains(text(), 'work')]")
        assert category_badge is not None
        print("✓ Category badge verified")

        print("Combined priority and category test passed")

    except Exception as exc:
        print("Combined priority and category test failed:", exc)
        raise

    finally:
        driver.quit()


if __name__ == "__main__":
    test_login_valid_credentials()
    test_login_invalid_credentials()
    test_register_login_task_scenarios()
    test_task_priority_levels()
    test_task_categories()
    test_task_editing_full_workflow()
    test_edit_modal_cancel()
    test_dark_mode_toggle()
