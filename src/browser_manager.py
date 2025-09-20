"""
Browser Manager for handling Selenium WebDriver interactions.

This module is responsible for:
- Connecting to a pre-existing Chrome browser session.
- Creating and managing the WebDriver instance.
- Providing utility functions for browser actions (e.g., opening a new tab).
"""
import logging
import socket
from urllib.parse import urlparse

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import WebDriverException

import config

class BrowserManager:
    """Manages the Selenium WebDriver instance."""
    def __init__(self, debugger_url: str):
        self.debugger_url = debugger_url
        self.driver = None

    def _is_debugger_port_open(self) -> bool:
        """Checks if the remote debugging port is open before trying to connect."""
        parsed_url = urlparse(self.debugger_url)
        hostname = parsed_url.hostname
        port = parsed_url.port

        if not hostname or not port:
            logging.error(f"Invalid debugger URL format: {self.debugger_url}")
            return False

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2) # 2 second timeout
        try:
            result = sock.connect_ex((hostname, port))
            if result == 0:
                logging.info(f"Successfully connected to socket at {hostname}:{port}. Port is open.")
                return True
            else:
                logging.error(f"Cannot connect to socket at {hostname}:{port}. Connection refused.")
                return False
        except socket.gaierror:
            logging.error(f"Hostname {hostname} could not be resolved.")
            return False
        finally:
            sock.close()

    def connect(self):
        """Connects to an existing Chrome session."""
        logging.info(f"Attempting to connect to Chrome at {self.debugger_url}...")

        if not self._is_debugger_port_open():
            raise ConnectionError(
                f"Pre-connection check failed: Port {urlparse(self.debugger_url).port} is not open. "
                "Please ensure Chrome is running in remote debugging mode."
            )

        chrome_options = Options()
        chrome_options.add_experimental_option("debuggerAddress", self.debugger_url.replace("http://", ""))

        try:
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            logging.info("Successfully connected to the browser and attached to the session.")
            return self.driver
        except WebDriverException as e:
            logging.error(f"A WebDriverException occurred. This often means a mismatch between ChromeDriver and Chrome browser or that the browser isn't ready.", exc_info=True)
            raise e
        except Exception as e:
            logging.error(f"An unexpected error occurred while connecting to the browser.", exc_info=True)
            raise e

    def open_new_tab(self, url: str):
        """Opens a new tab and switches to it."""
        if self.driver:
            self.driver.execute_script(f"window.open('{url}', '_blank');")
            self.driver.switch_to.window(self.driver.window_handles[-1])
            logging.info(f"Opened new tab: {url}")

    def close_current_tab(self):
        """Closes the current tab and switches back to the first one."""
        if self.driver and len(self.driver.window_handles) > 1:
            logging.info(f"Closing tab: {self.driver.title}")
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[0])
            logging.info(f"Switched back to tab: {self.driver.title}")

    def quit(self):
        """Quits the entire browser session (use with caution)."""
        if self.driver:
            self.driver.quit()
            logging.info("Browser session terminated.")

if __name__ == '__main__':
    # Example usage:
    logging.basicConfig(level=logging.INFO)
    manager = BrowserManager(config.CHROME_DEBUGGER_URL)
    try:
        driver = manager.connect()
        original_window = driver.window_handles[0]
        manager.open_new_tab(config.TARGET_URL)
        logging.info(f"Current page title: {driver.title}")
        time.sleep(2)
        manager.close_current_tab()
        logging.info("Switched back to the original tab.")
    except Exception as e:
        logging.error(f"An error occurred during example execution: {e}")
    finally:
        logging.info("Script finished. Browser remains open.")
