# Selenium Test Setup for Weekly Planner

## 1. Install dependencies

```bash
pip install selenium
pip install -r requirements.txt
```

## 2. Install browser driver

- Chrome: https://sites.google.com/chromium.org/driver/
- Firefox: https://github.com/mozilla/geckodriver/releases

Put the driver executable in your PATH or project folder.

## 3. Start Flask app

```bash
python app.py
```

## 4. Run Selenium test

```bash
python tests_selenium.py
```

## 5. Expected behavior

- Register a new user
- Login
- Add a task on the first day
- Mark task complete
- Delete task
- Logout

## 6. Troubleshooting

- `WebDriverException`: check browser-driver version compatibility
- `TimeoutException`: make sure `python app.py` is running and reachable at `127.0.0.1:5000`
- If using headless, uncomment `options.add_argument('--headless')` in `tests_selenium.py`
