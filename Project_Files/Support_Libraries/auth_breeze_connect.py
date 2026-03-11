import os
import sys
import glob
import dash
import math
import urllib
import zipfile
import openpyxl
import warnings

from datetime import datetime, date, time, timezone, timedelta
from time import sleep
from pyotp import TOTP
from selenium import webdriver
from breeze_connect import BreezeConnect
import Project_Files.Support_Libraries.glob_var as var

instrument_folder = var.instrument_folder


class Connect_Breeze():

    def __init__(self):
        return

    @staticmethod
    def new_generate_token(api_key, userID, pwd, totp_key):
        """
        Logs into ICICI Direct via Breeze API, generates a session token,
        saves it with timestamp to a text file, and returns it.

        File format (generated_token.txt):
            <token>
            Generated on: YYYY-MM-DD HH:MM:SS
        """
        try:
            # Initialize Chrome WebDriver
            browser = webdriver.Chrome()

            # Go to ICICI Direct login page
            browser.get("https://api.icicidirect.com/apiuser/login?api_key=" + urllib.parse.quote_plus(api_key))
            browser.implicitly_wait(5)

            # Enter username & password
            username = browser.find_element("xpath",
                                            '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[1]/input')
            password = browser.find_element("xpath",
                                            '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[3]/div/input')
            username.send_keys(userID)
            password.send_keys(pwd)

            # Checkbox + Login button
            browser.find_element("xpath",
                                 '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[4]/div/input').click()
            browser.find_element("xpath",
                                 '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[5]/input[1]').click()
            sleep(2)

            # Send OTP using TOTP
            pin = browser.find_element("xpath",
                                       '/html/body/form/div[2]/div/div/div[2]/div/div[2]/div[2]/div[3]/div/div[1]/input')
            totp = TOTP(totp_key)
            otp = totp.now()
            pin.send_keys(otp)

            # Submit OTP
            browser.find_element("xpath",
                                 '/html/body/form/div[2]/div/div/div[2]/div/div[2]/div[2]/div[4]/input[1]').click()
            sleep(2)

            # Extract token from URL
            temp_token = browser.current_url.split('apisession=')[1][:8]
            print(f'✅ Token generated successfully: {temp_token}')

            # --- ✅ Save token + date ---
            token_file_path = os.path.join(instrument_folder, "generated_token.txt")
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with open(token_file_path, "w") as f:
                f.write(f"{temp_token}\nGenerated on: {current_time}\n")

            print(f'💾 Token saved to: {token_file_path}')
            print(f'📅 Token generated on: {current_time}')

            browser.quit()
            return temp_token

        except Exception as e:
            print(f"⚠️ Error while generating token: {e}")
            return "Error while generating token, please try to reauthenticate on ICICI Direct platform"

    @staticmethod
    def generate_token(api_key, userID, pwd, totp_key):
        try:

            browser = webdriver.Chrome()
            # Logining Into website of ICICI Direct and Authenticate with username and password
            browser.get("https://api.icicidirect.com/apiuser/login?api_key=" + urllib.parse.quote_plus(api_key))
            browser.implicitly_wait(5)
            username = browser.find_element("xpath", '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[1]/input')
            password = browser.find_element("xpath",
                                            '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[3]/div/input')
            username.send_keys(userID)
            password.send_keys(pwd)

            # Checkbox
            browser.find_element("xpath", '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[4]/div/input').click()

            # Click Login Button
            browser.find_element("xpath", '/html/body/form/div[2]/div/div/div[1]/div[2]/div/div[5]/input[1]').click()
            sleep(2)

            # Sending OTP to authenticate
            pin = browser.find_element("xpath",
                                       '/html/body/form/div[2]/div/div/div[2]/div/div[2]/div[2]/div[3]/div/div[1]/input')
            totp = TOTP(totp_key)
            token = totp.now()
            pin.send_keys(token)

            # getting the token from URL
            browser.find_element("xpath",
                                 '/html/body/form/div[2]/div/div/div[2]/div/div[2]/div[2]/div[4]/input[1]').click()
            sleep(2)
            temp_token = browser.current_url.split('apisession=')[1][:8]
            print(f'token key = {temp_token}')
            return temp_token

        except:

            return "Error while generating token,Please try to reauthenticate on ICICI direct platform"

    @staticmethod
    def login(breeze):

        file = open(instrument_folder + "new_security.txt", "r")
        keys = file.read().split()  # Get a List of keys
        api_key = keys[0]
        key_secret = keys[1]
        breeze = BreezeConnect(api_key=api_key)
        token = 0
        counter = 0
        userID = keys[2]
        pwd = keys[3]
        totp_key = keys[4]

        while counter < 5:

            token = Connect_Breeze.generate_token(api_key, userID, pwd, totp_key)

            if Connect_Breeze.validate_token(token) == "Success":

                breeze.generate_session(api_secret=key_secret, session_token=token)
                breeze.ws_connect()

                counter = 10

            else:

                print(f"Attempt {counter}:Authentication unsuccessful.Trying Again.....")

            counter += 1

        return breeze

    @staticmethod
    def new_login(breeze):
        """
        Breeze login logic:
        - Reads credentials from new_security.txt
        - Reuses token from generated_token.txt if not older than 1 hour
        - Else regenerates token using generate_token()
        - Validates token before use
        """
        import os
        from datetime import datetime, timedelta

        token_file_path = os.path.join(instrument_folder, "generated_token.txt")

        # -------------------- READ SECURITY DETAILS --------------------
        with open(instrument_folder + "new_security.txt", "r") as file:
            keys = file.read().split()
        api_key = keys[0]
        key_secret = keys[1]
        userID = keys[2]
        pwd = keys[3]
        totp_key = keys[4]

        breeze = BreezeConnect(api_key=api_key)
        token = None
        use_existing = False

        # -------------------- CHECK EXISTING TOKEN --------------------
        if os.path.exists(token_file_path):
            try:
                with open(token_file_path, "r") as f:
                    lines = f.readlines()
                    if len(lines) >= 2:
                        saved_token = lines[0].strip()
                        saved_time_str = lines[1].replace("Generated on:", "").strip()
                        saved_time = datetime.strptime(saved_time_str, "%Y-%m-%d %H:%M:%S")
                        age = datetime.now() - saved_time

                        if age < timedelta(hours=1):
                            print(f"🕒 Using existing token (age: {age}) → {saved_token}")
                            token = saved_token
                            use_existing = True
                        else:
                            print("⚠️ Token expired (>1 hour). Will generate new token...")
            except Exception as e:
                print(f"⚠️ Could not read token file: {e}")

        # -------------------- GENERATE NEW TOKEN IF NEEDED --------------------
        if not use_existing or token is None:
            token = Connect_Breeze.new_generate_token(api_key, userID, pwd, totp_key)

            # Save the new token with timestamp
            try:
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open(token_file_path, "w") as f:
                    f.write(f"{token}\nGenerated on: {current_time}\n")
                print(f"✅ Token saved at {current_time}")
            except Exception as e:
                print(f"⚠️ Could not save new token: {e}")

        # -------------------- VALIDATE AND LOGIN --------------------
        counter = 0
        while counter < 5:
            if Connect_Breeze.validate_token(token) == "Success":
                try:
                    breeze.generate_session(api_secret=key_secret, session_token=token)
                    breeze.ws_connect()
                    print("✅ Breeze API login successful.")
                    return breeze
                except Exception as e:

                    print(f"⚠️ Session creation failed: {e}")
                    Connect_Breeze.new_generate_token(api_key, userID, pwd, totp_key)
                    print(f"⚠️ Trying to generate new token...")
                    break
            else:
                print(f"Attempt {counter + 1}: Authentication failed. Regenerating token...")
                token = Connect_Breeze.new_generate_token(api_key, userID, pwd, totp_key)
                counter += 1

        print("❌ Failed to authenticate after multiple attempts.")
        return breeze

    @staticmethod
    def sign_out(breeze, Option_Chain, NIFTY_Stocks, NIFTY_Index):

        Option_Chain.unsubscribe_SP_list()
        NIFTY_Stocks.un_subscribe_ticks()
        NIFTY_Index.un_subscribe_ticks()

        breeze.ws_disconnect()

        return

    @staticmethod
    def log_back():

        try:

            msg = "Restarting session"

            Connect_Breeze.sign_out()

            Connect_Breeze.login()

            return "Success"

        except Exception as e:

            return e

    @staticmethod
    def validate_token(token):

        if len(token) > 1 and len(token) < 20:

            return "Success"

        else:

            return "Failed to get valid token"


