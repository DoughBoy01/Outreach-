"""
LinkedIn Automation Core Module

This module handles LinkedIn automation using Playwright for browser automation.
Includes anti-detection measures and rate limiting.
"""

import asyncio
import random
import json
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, TimeoutError
from loguru import logger
from app.config import get_settings

settings = get_settings()


class LinkedInAutomation:
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.is_logged_in = False
        self.session_cookies: Optional[List[Dict]] = None

    async def start_browser(self):
        """Initialize Playwright browser with anti-detection measures"""
        playwright = await async_playwright().start()

        # Launch browser with stealth settings
        self.browser = await playwright.chromium.launch(
            headless=settings.headless_browser,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process'
            ]
        )

        # Create context with realistic user agent and viewport
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
        )

        # Add stealth scripts
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        self.page = await self.context.new_page()
        logger.info("Browser initialized successfully")

    async def close_browser(self):
        """Close browser and cleanup"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        logger.info("Browser closed")

    async def human_delay(self, min_seconds: Optional[int] = None, max_seconds: Optional[int] = None):
        """Random delay to simulate human behavior"""
        min_delay = min_seconds or settings.min_delay_seconds
        max_delay = max_seconds or settings.max_delay_seconds
        delay = random.uniform(min_delay, max_delay)
        logger.debug(f"Human delay: {delay:.2f} seconds")
        await asyncio.sleep(delay)

    async def random_mouse_movement(self):
        """Simulate random mouse movements"""
        if not self.page:
            return

        for _ in range(random.randint(2, 5)):
            x = random.randint(100, 1800)
            y = random.randint(100, 1000)
            await self.page.mouse.move(x, y)
            await asyncio.sleep(random.uniform(0.1, 0.3))

    async def login(self, email: str, password: str) -> bool:
        """
        Login to LinkedIn with credentials

        Returns:
            bool: True if login successful, False otherwise
        """
        try:
            if not self.page:
                await self.start_browser()

            logger.info(f"Attempting to login with email: {email}")

            # Navigate to LinkedIn login page
            await self.page.goto('https://www.linkedin.com/login', wait_until='domcontentloaded')
            await self.human_delay(2, 4)

            # Fill in credentials with human-like typing
            await self.page.fill('#username', email)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            await self.page.fill('#password', password)
            await asyncio.sleep(random.uniform(0.5, 1.5))

            # Random mouse movement before clicking login
            await self.random_mouse_movement()

            # Click login button
            await self.page.click('button[type="submit"]')

            # Wait for navigation
            await self.page.wait_for_load_state('networkidle', timeout=30000)
            await self.human_delay(3, 5)

            # Check if login was successful
            current_url = self.page.url
            if 'feed' in current_url or 'mynetwork' in current_url:
                self.is_logged_in = True
                self.session_cookies = await self.context.cookies()
                logger.info("✅ Login successful")
                return True
            elif 'checkpoint' in current_url or 'challenge' in current_url:
                logger.error("❌ Login failed: Security checkpoint or CAPTCHA required")
                return False
            else:
                logger.error(f"❌ Login failed: Unexpected URL - {current_url}")
                return False

        except TimeoutError:
            logger.error("❌ Login failed: Timeout waiting for page load")
            return False
        except Exception as e:
            logger.error(f"❌ Login failed with exception: {str(e)}")
            return False

    async def restore_session(self, cookies: List[Dict]) -> bool:
        """Restore session from saved cookies"""
        try:
            if not self.context:
                await self.start_browser()

            await self.context.add_cookies(cookies)
            await self.page.goto('https://www.linkedin.com/feed/', wait_until='domcontentloaded')
            await self.human_delay(2, 3)

            current_url = self.page.url
            if 'feed' in current_url:
                self.is_logged_in = True
                self.session_cookies = cookies
                logger.info("✅ Session restored successfully")
                return True
            else:
                logger.warning("⚠️ Session restoration failed, cookies may be expired")
                return False

        except Exception as e:
            logger.error(f"❌ Session restoration failed: {str(e)}")
            return False

    async def send_connection_request(
        self,
        profile_url: str,
        message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a connection request to a LinkedIn profile

        Args:
            profile_url: LinkedIn profile URL
            message: Optional personalized note (max 300 characters)

        Returns:
            Dict with success status and details
        """
        try:
            if not self.is_logged_in:
                return {
                    "success": False,
                    "error": "Not logged in to LinkedIn",
                    "profile_url": profile_url
                }

            logger.info(f"Sending connection request to: {profile_url}")

            # Navigate to profile
            await self.page.goto(profile_url, wait_until='domcontentloaded')
            await self.human_delay(3, 5)
            await self.random_mouse_movement()

            # Look for "Connect" button
            connect_button = None
            possible_selectors = [
                'button:has-text("Connect")',
                'button[aria-label*="Connect"]',
                '.pvs-profile-actions button:has-text("Connect")'
            ]

            for selector in possible_selectors:
                try:
                    connect_button = await self.page.wait_for_selector(selector, timeout=5000)
                    if connect_button:
                        break
                except:
                    continue

            if not connect_button:
                return {
                    "success": False,
                    "error": "Connect button not found - may already be connected",
                    "profile_url": profile_url
                }

            # Click connect button
            await connect_button.click()
            await self.human_delay(1, 2)

            # Check if "Add a note" option appears
            if message:
                try:
                    # Click "Add a note" button
                    add_note_button = await self.page.wait_for_selector(
                        'button:has-text("Add a note")',
                        timeout=3000
                    )
                    if add_note_button:
                        await add_note_button.click()
                        await asyncio.sleep(1)

                        # Type the message
                        message_box = await self.page.wait_for_selector(
                            'textarea[name="message"]',
                            timeout=3000
                        )
                        if message_box:
                            # Limit to 300 characters
                            truncated_message = message[:300]
                            await message_box.fill(truncated_message)
                            await asyncio.sleep(random.uniform(1, 2))

                except:
                    logger.warning("Could not add personalized note, sending without note")

            # Click "Send" button
            send_button = await self.page.wait_for_selector(
                'button:has-text("Send")',
                timeout=5000
            )
            if send_button:
                await send_button.click()
                await self.human_delay(2, 3)

                logger.info(f"✅ Connection request sent to: {profile_url}")
                return {
                    "success": True,
                    "profile_url": profile_url,
                    "message_sent": message is not None,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "success": False,
                    "error": "Send button not found",
                    "profile_url": profile_url
                }

        except TimeoutError:
            logger.error(f"❌ Timeout sending connection request to: {profile_url}")
            return {
                "success": False,
                "error": "Timeout waiting for elements",
                "profile_url": profile_url
            }
        except Exception as e:
            logger.error(f"❌ Error sending connection request: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "profile_url": profile_url
            }

    async def send_message(self, profile_url: str, message: str) -> Dict[str, Any]:
        """
        Send a message to an existing connection

        Args:
            profile_url: LinkedIn profile URL
            message: Message content

        Returns:
            Dict with success status and details
        """
        try:
            if not self.is_logged_in:
                return {
                    "success": False,
                    "error": "Not logged in to LinkedIn"
                }

            logger.info(f"Sending message to: {profile_url}")

            # Navigate to profile
            await self.page.goto(profile_url, wait_until='domcontentloaded')
            await self.human_delay(2, 4)
            await self.random_mouse_movement()

            # Click "Message" button
            message_button = await self.page.wait_for_selector(
                'button:has-text("Message")',
                timeout=5000
            )
            if not message_button:
                return {
                    "success": False,
                    "error": "Message button not found - may not be connected yet"
                }

            await message_button.click()
            await self.human_delay(1, 2)

            # Find message input box
            message_box = await self.page.wait_for_selector(
                '.msg-form__contenteditable',
                timeout=5000
            )
            if not message_box:
                return {
                    "success": False,
                    "error": "Message input box not found"
                }

            # Type message with human-like delays
            await message_box.click()
            await asyncio.sleep(0.5)
            await message_box.fill(message)
            await self.human_delay(1, 2)

            # Send message
            send_button = await self.page.wait_for_selector(
                'button[type="submit"]:has-text("Send")',
                timeout=5000
            )
            if send_button:
                await send_button.click()
                await self.human_delay(2, 3)

                logger.info(f"✅ Message sent to: {profile_url}")
                return {
                    "success": True,
                    "profile_url": profile_url,
                    "timestamp": datetime.utcnow().isoformat()
                }

        except Exception as e:
            logger.error(f"❌ Error sending message: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def scrape_profile(self, profile_url: str) -> Dict[str, Any]:
        """
        Scrape basic information from a LinkedIn profile

        Args:
            profile_url: LinkedIn profile URL

        Returns:
            Dict with profile data
        """
        try:
            if not self.is_logged_in:
                return {"success": False, "error": "Not logged in"}

            logger.info(f"Scraping profile: {profile_url}")

            await self.page.goto(profile_url, wait_until='domcontentloaded')
            await self.human_delay(2, 4)

            profile_data = {
                "linkedin_url": profile_url,
                "scraped_at": datetime.utcnow().isoformat()
            }

            # Extract name
            try:
                name_element = await self.page.wait_for_selector('h1.text-heading-xlarge', timeout=3000)
                if name_element:
                    full_name = await name_element.inner_text()
                    profile_data["full_name"] = full_name.strip()

                    # Split name
                    name_parts = full_name.strip().split()
                    if len(name_parts) >= 2:
                        profile_data["first_name"] = name_parts[0]
                        profile_data["last_name"] = " ".join(name_parts[1:])
            except:
                logger.warning("Could not extract name")

            # Extract headline
            try:
                headline_element = await self.page.wait_for_selector('.text-body-medium', timeout=3000)
                if headline_element:
                    profile_data["headline"] = (await headline_element.inner_text()).strip()
            except:
                logger.warning("Could not extract headline")

            # Extract location
            try:
                location_element = await self.page.query_selector('.text-body-small.inline.t-black--light.break-words')
                if location_element:
                    profile_data["location"] = (await location_element.inner_text()).strip()
            except:
                logger.warning("Could not extract location")

            # Extract current position
            try:
                position_element = await self.page.query_selector('.pvs-entity__caption-wrapper')
                if position_element:
                    position_text = await position_element.inner_text()
                    # Parse company and title from position text
                    if '·' in position_text:
                        parts = position_text.split('·')
                        if len(parts) >= 2:
                            profile_data["company"] = parts[0].strip()
            except:
                logger.warning("Could not extract position details")

            logger.info(f"✅ Profile scraped successfully: {profile_data.get('full_name', 'Unknown')}")
            return {
                "success": True,
                "data": profile_data
            }

        except Exception as e:
            logger.error(f"❌ Error scraping profile: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_cookies(self) -> List[Dict]:
        """Get current session cookies"""
        if self.context:
            return await self.context.cookies()
        return []


# Singleton instance
linkedin_bot: Optional[LinkedInAutomation] = None


def get_linkedin_bot() -> LinkedInAutomation:
    """Get or create LinkedIn bot instance"""
    global linkedin_bot
    if linkedin_bot is None:
        linkedin_bot = LinkedInAutomation()
    return linkedin_bot
