import asyncio
from playwright.async_api import async_playwright, expect
import pytest
import time
import random
import string

BASE_URL = "http://127.0.0.1:5000"


def random_string(n=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=n))


@pytest.mark.asyncio
async def test_login_valid_credentials():
    """Test login with valid credentials"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aastha"
        password = "aastha"
        
        try:
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            print("✓ Valid login test passed")
            
        except Exception as exc:
            print(f"✗ Valid login test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_login_invalid_credentials():
    """Test login with invalid credentials"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "wronguser"
        password = "wrongpassword"
        
        try:
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            
            await page.wait_for_selector(".error-message", timeout=15000)
            print("✓ Invalid login test passed")
            
        except Exception as exc:
            print(f"✗ Invalid login test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_register_login_task_scenarios():
    """Test registration, login, and basic task scenarios"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "test_" + random_string(6)
        password = "Data123!"
        
        try:
            # 1. Register new user
            await page.goto(f"{BASE_URL}/register")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.fill("#confirm_password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
            print("✓ Registration passed")
            
            # 2. Login with valid credentials
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            print("✓ Login after registration passed")
            
            # 3. Add 1 task and complete it
            first_task_title = "Task1_" + random_string(4)
            await page.fill(".day-card:first-child .task-input", first_task_title)
            await page.click(".day-card:first-child .btn-add-task")
            await page.wait_for_timeout(2000)
            
            await page.wait_for_selector(f":has-text('{first_task_title}')", timeout=10000)
            
            # Complete the task
            await page.click(".task-item:has-text('" + first_task_title + "') .task-checkbox")
            await page.wait_for_timeout(1000)
            print("✓ Task creation and completion passed")
            
            # 4. Logout
            await page.click("text=Logout")
            await page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
            print("✓ Logout passed")
            print("✓ Registration + login + task flow passed")
            
        except Exception as exc:
            print(f"✗ Combined flow test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_task_priority_levels():
    """Test creating tasks with different priority levels"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aasthajain"
        password = "sample"
        priorities = ["high", "medium", "low"]
        
        try:
            # Login
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            await page.wait_for_timeout(1000)
            
            # Create tasks with different priorities
            for priority in priorities:
                task_title = f"Priority_{priority.upper()}_" + random_string(4)
                
                # Add task
                await page.fill(".day-card:first-child .task-input", task_title)
                await page.click(".day-card:first-child .btn-add-task")
                await page.wait_for_timeout(3000)
                await page.wait_for_load_state('domcontentloaded')
                
                # Find task and edit
                await page.wait_for_selector(f":has-text('{task_title}')", timeout=10000)
                
                await page.click(f".task-item:has-text('{task_title}') .task-edit")
                await page.wait_for_timeout(500)
                
                # Set priority
                await page.select_option("#editPriority", priority)
                await page.wait_for_timeout(500)
                
                # Save
                await page.click("button:has-text('Save Changes')")
                await page.locator("#editModal").wait_for(state="hidden", timeout=10000)
                await page.wait_for_timeout(2000)
                await page.wait_for_load_state('domcontentloaded')
                
                print(f"✓ Priority {priority} test passed")
            
            print("✓ All priority level tests passed")
            
        except Exception as exc:
            print(f"✗ Priority level test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_task_categories():
    """Test creating tasks with different categories"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aasthajain"
        password = "sample"
        categories = ["personal", "work", "health", "finance", "other"]
        
        try:
            # Login
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            await page.wait_for_timeout(1000)
            
            # Create tasks with different categories on Wednesday (day 3)
            for category in categories:
                task_title = f"Category_{category.capitalize()}_" + random_string(4)
                
                # Wednesday is the 3rd card (0-indexed = 2)
                wednesday_locator = ".day-card >> nth=2"
                
                # Add task
                await page.fill(f"{wednesday_locator} >> .task-input", task_title)
                await page.click(f"{wednesday_locator} >> .btn-add-task")
                await page.wait_for_timeout(3000)
                await page.wait_for_load_state('domcontentloaded')
                
                # Find task and edit
                await page.wait_for_selector(f":has-text('{task_title}')", timeout=10000)
                
                await page.click(f".task-item:has-text('{task_title}') .task-edit")
                await page.wait_for_timeout(500)
                
                # Set category
                await page.select_option("#editCategory", category)
                await page.wait_for_timeout(500)
                
                # Save
                await page.click("button:has-text('Save Changes')")
                await page.locator("#editModal").wait_for(state="hidden", timeout=10000)
                await page.wait_for_timeout(2000)
                await page.wait_for_load_state('domcontentloaded')
                
                print(f"✓ Category {category} test passed")
            
            print("✓ All category tests passed")
            
        except Exception as exc:
            print(f"✗ Category test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_task_editing_full_workflow():
    """Test editing a task with all fields"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aasthajain"
        password = "sample"
        
        try:
            # Login
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            await page.wait_for_timeout(1000)
            
            # Create a task on Wednesday
            task_title = "EditTest_" + random_string(6)
            wednesday_locator = ".day-card >> nth=2"
            
            await page.fill(f"{wednesday_locator} >> .task-input", task_title)
            await page.click(f"{wednesday_locator} >> .btn-add-task")
            await page.wait_for_timeout(3000)
            await page.wait_for_load_state('domcontentloaded')
            
            # Find and edit task
            await page.wait_for_selector(f":has-text('{task_title}')", timeout=10000)
            
            await page.click(f".task-item:has-text('{task_title}') .task-edit")
            await page.wait_for_timeout(500)
            
            # Fill all fields
            new_title = "Updated_" + task_title
            await page.fill("#editTitle", new_title)
            await page.fill("#editDescription", "This is a test description")
            await page.select_option("#editPriority", "high")
            await page.select_option("#editCategory", "work")
            await page.fill("#editNotes", "Important notes for this task")
            await page.fill("#editTime", "90")
            
            # Save
            await page.click("button:has-text('Save Changes')")
            await page.locator("#editModal").wait_for(state="hidden", timeout=10000)
            await page.wait_for_timeout(2000)
            await page.wait_for_load_state('domcontentloaded')
            
            # Verify changes
            await page.wait_for_selector(f":has-text('{new_title}')", timeout=10000)
            print("✓ Title update verified")
            
            # Verify priority badge
            priority_badge_exists = await page.query_selector(".task-item:has-text('" + new_title + "') .priority-badge.priority-high")
            assert priority_badge_exists is not None, "Priority badge not found"
            print("✓ Priority update verified")
            
            category_badge_exists = await page.query_selector(".task-item:has-text('" + new_title + "') .category-badge:has-text('work')")
            assert category_badge_exists is not None, "Category badge not found"
            print("✓ Category update verified")
            
            print("✓ All task editing tests passed")
            
        except Exception as exc:
            print(f"✗ Task editing test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_edit_modal_cancel():
    """Test that cancel button closes the edit modal without saving"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aasthajain"
        password = "sample"
        
        try:
            # Login
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            await page.wait_for_timeout(1000)
            
            # Create a task
            task_title = "CancelTest_" + random_string(6)
            task_input = await page.query_selector(".day-card:first-child .task-input")
            await task_input.fill(task_title)
            await page.click(".day-card:first-child .btn-add-task")
            await page.wait_for_timeout(3000)
            await page.wait_for_load_state('domcontentloaded')
            
            # Get original priority
            original_priority = await page.get_attribute(f".task-item:has-text('{task_title}')", "data-priority")
            
            # Open edit modal
            await page.click(f".task-item:has-text('{task_title}') .task-edit")
            await page.wait_for_timeout(500)
            
            # Try to change priority
            await page.select_option("#editPriority", "high")
            await page.wait_for_timeout(500)
            
            # Click cancel
            await page.click("#cancelEdit")
            await page.locator("#editModal").wait_for(state="hidden", timeout=10000)
            await page.wait_for_timeout(1000)
            
            # Verify priority didn't change
            current_priority = await page.get_attribute(f".task-item:has-text('{task_title}')", "data-priority")
            assert current_priority == original_priority, "Priority should not have changed"
            
            print("✓ Cancel button successfully prevents changes")
            print("✓ Edit modal cancel test passed")
            
        except Exception as exc:
            print(f"✗ Edit modal cancel test failed: {exc}")
            raise
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_dark_mode_toggle():
    """Test toggling dark mode on/off"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        username = "aasthajain"
        password = "sample"
        
        try:
            # Login
            await page.goto(f"{BASE_URL}/login")
            await page.fill("#username", username)
            await page.fill("#password", password)
            await page.click("button.btn-primary")
            await page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)
            await page.wait_for_timeout(1000)
            
            # Get initial theme
            initial_classes = await page.get_attribute("body", "class")
            print(f"✓ Initial theme: {'dark' if initial_classes and 'dark-mode' in initial_classes else 'light'}")
            
            # Get initial icon
            initial_icon = await page.text_content("#themeToggle")
            print(f"✓ Initial icon: {initial_icon}")
            
            # Toggle to dark mode
            await page.click("#themeToggle")
            await page.wait_for_timeout(500)
            
            # Verify dark mode is applied
            body_classes = await page.get_attribute("body", "class")
            assert body_classes and "dark-mode" in body_classes, "Dark mode not applied"
            print("✓ Dark mode enabled")
            
            # Check icon changed
            dark_icon = await page.text_content("#themeToggle")
            assert dark_icon != initial_icon, "Icon should have changed"
            print(f"✓ Icon changed to: {dark_icon}")
            
            await page.wait_for_timeout(1000)
            
            # Toggle back to light mode
            await page.click("#themeToggle")
            await page.wait_for_timeout(500)
            
            # Verify light mode is restored
            body_classes = await page.get_attribute("body", "class")
            assert body_classes is None or "dark-mode" not in body_classes, "Dark mode should be disabled"
            print("✓ Light mode restored")
            
            # Check icon changed back
            light_icon = await page.text_content("#themeToggle")
            assert light_icon == initial_icon, "Icon should have changed back"
            print(f"✓ Icon changed back to: {light_icon}")
            
            print("✓ Dark mode toggle test passed")
            
        except Exception as exc:
            print(f"✗ Dark mode test failed: {exc}")
            raise
        finally:
            await browser.close()


async def main():
    """Run all Playwright tests"""
    tests = [
        ("Valid Login", test_login_valid_credentials),
        ("Invalid Login", test_login_invalid_credentials),
        ("Register & Login & Tasks", test_register_login_task_scenarios),
        ("Task Priority Levels", test_task_priority_levels),
        ("Task Categories", test_task_categories),
        ("Task Editing Full Workflow", test_task_editing_full_workflow),
        ("Edit Modal Cancel", test_edit_modal_cancel),
        ("Dark Mode Toggle", test_dark_mode_toggle),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"Running: {test_name}")
        print('='*60)
        try:
            await test_func()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"FAILED: {test_name}")
    
    print(f"\n{'='*60}")
    print(f"Test Results: {passed} passed, {failed} failed")
    print('='*60)


if __name__ == "__main__":
    asyncio.run(main())
