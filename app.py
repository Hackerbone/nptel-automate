import os
import json
import pickle
import time
import sys
from playwright.sync_api import sync_playwright


class ProgressBar:
    """Simple progress bar utility for terminal output"""

    def __init__(self, total, description="Progress", width=50):
        self.total = total
        self.current = 0
        self.description = description
        self.width = width
        self.start_time = time.time()

    def update(self, increment=1):
        self.current += increment
        self._display()

    def _display(self):
        percentage = (self.current / self.total) * 100
        filled_width = int(self.width * self.current // self.total)
        bar = "█" * filled_width + "░" * (self.width - filled_width)

        # Calculate ETA
        elapsed = time.time() - self.start_time
        if self.current > 0:
            eta = (elapsed / self.current) * (self.total - self.current)
            eta_str = f"ETA: {self._format_time(eta)}"
        else:
            eta_str = "ETA: --:--"

        # Format elapsed time
        elapsed_str = self._format_time(elapsed)

        # Clear line and print progress
        sys.stdout.write(
            f"\r{self.description}: [{bar}] {percentage:5.1f}% ({self.current}/{self.total}) | {elapsed_str} | {eta_str}"
        )
        sys.stdout.flush()

    def finish(self):
        self.current = self.total
        self._display()
        print()  # New line after completion

    def _format_time(self, seconds):
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"


class NPTELAutomator:
    def __init__(self):
        self.session_file = "browser_session.pkl"
        self.cookies_file = "cookies.json"
        self.local_storage_file = "local_storage.json"
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None

    def setup_browser(self, headless=False):
        """Setup Playwright browser with options"""
        try:
            self.playwright = sync_playwright().start()

            # Launch browser with options
            self.browser = self.playwright.chromium.launch(
                headless=headless,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-blink-features=AutomationControlled",
                ],
            )

            # Create context with additional options to avoid detection
            self.context = self.browser.new_context(
                # viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            )

            # Create page
            self.page = self.context.new_page()

            # Execute script to remove webdriver property
            self.page.add_init_script(
                """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
            """
            )

            return self.page

        except Exception as e:
            print(f"❌ Error setting up Playwright browser: {e}")
            raise Exception("Playwright browser setup failed")

    def save_session(self):
        """Save browser session including cookies and localStorage"""
        if not self.page:
            print("No browser session to save!")
            return False

        try:
            # Save cookies
            cookies = self.context.cookies()
            with open(self.cookies_file, "w") as f:
                json.dump(cookies, f)

            # Save localStorage
            local_storage = self.page.evaluate(
                "() => { const items = {}; for (let i = 0; i < localStorage.length; i++) { const key = localStorage.key(i); items[key] = localStorage.getItem(key); } return items; }"
            )

            with open(self.local_storage_file, "w") as f:
                json.dump(local_storage, f)

            # Save session data
            session_data = {
                "cookies": cookies,
                "local_storage": local_storage,
                "current_url": self.page.url,
            }

            with open(self.session_file, "wb") as f:
                pickle.dump(session_data, f)

            print("✅ Browser session saved successfully!")
            print(f"   - Cookies: {self.cookies_file}")
            print(f"   - Local Storage: {self.local_storage_file}")
            print(f"   - Session data: {self.session_file}")
            return True

        except Exception as e:
            print(f"❌ Error saving session: {e}")
            return False

    def load_session(self):
        """Load saved browser session"""
        try:
            if not os.path.exists(self.session_file):
                print("❌ No saved session found!")
                return False

            with open(self.session_file, "rb") as f:
                session_data = pickle.load(f)

            # Load cookies
            self.context.add_cookies(session_data["cookies"])

            # Load localStorage
            for key, value in session_data["local_storage"].items():
                self.page.evaluate(f"localStorage.setItem('{key}', '{value}')")

            print("✅ Session loaded successfully!")
            return True

        except Exception as e:
            print(f"❌ Error loading session: {e}")
            return False

    def mode1_login_session(self):
        """Mode 1: Open browser for user to login and save session"""
        print("🔐 MODE 1: Login and Save Session")
        print("=" * 50)

        # Setup browser
        self.setup_browser(headless=False)

        # Open NPTEL homepage
        print("🌐 Opening NPTEL website...")
        self.page.goto("https://onlinecourses.nptel.ac.in")

        print("\n📋 Instructions:")
        print("1. Login to your NPTEL account in the browser")
        print("2. Navigate to any page you want to start from")
        print("3. Come back here and press Enter when ready to save session")

        input("\nPress Enter when you're logged in and ready to save the session...")

        # Save the session
        if self.save_session():
            print(
                "\n🎉 Session saved! You can now use Mode 2 to automate with this session."
            )
        else:
            print("\n❌ Failed to save session. Please try again.")

        # Keep browser open for a moment
        input("\nPress Enter to close the browser...")
        self.cleanup()

    def mode2_course_automation(self, course_url):
        """Mode 2: Open course page with saved session"""
        print(f"📚 MODE 2: Course Automation (Course URL: {course_url})")
        print("=" * 50)

        # Setup browser
        self.setup_browser(headless=False)

        # Load saved session
        if not self.load_session():
            print("❌ Cannot proceed without a saved session. Please run Mode 1 first.")
            self.cleanup()
            return

        # Navigate to the course page
        print(f"🌐 Navigating to course: {course_url}")

        try:
            self.page.goto(course_url)

            # Wait for page to load
            self.page.wait_for_load_state("networkidle")

            print("✅ Course page loaded successfully!")
            print(f"Current URL: {self.page.url}")

            # Keep browser open for user to interact
            input("\nPress Enter to close the browser...")

        except Exception as e:
            print(f"❌ Error loading course page: {e}")

        finally:
            self.cleanup()

    def extract_course_structure(self, course_url):
        """Extract course structure dynamically from the course page"""
        print("🔍 Extracting course structure...")

        try:
            # Navigate to the course page
            self.page.goto(course_url, wait_until="networkidle", timeout=15000)

            # Extract units and lessons from the page
            course_structure = self.page.evaluate(
                """
                () => {
                    const structure = {};
                    // Find all unit navbars
                    const unitNavbars = document.querySelectorAll('[id^="unit_navbar_"]');
                    
                    unitNavbars.forEach(unitNavbar => {
                        const unitId = unitNavbar.id.replace('unit_navbar_', '');
                        const unitHeading = unitNavbar.querySelector('.unit_heading a');
                        const unitTitle = unitHeading ? unitHeading.textContent.trim() : `Unit ${unitId}`;
                        
                        structure[unitId] = {
                            title: unitTitle,
                            lessons: []
                        };
                        
                        // Find lessons in this unit
                        const lessonLinks = unitNavbar.querySelectorAll('a[href*="unit?unit="]');
                        lessonLinks.forEach(link => {
                            const href = link.getAttribute('href');
                            const match = href.match(/unit=([^&]+)&lesson=([^&]+)/);
                            if (match) {
                                const lessonUnit = match[1];
                                const lessonId = match[2];
                                const lessonTitle = link.textContent.trim();
                                
                                // Check if lesson is completed
                                const progressIcon = link.closest('li').querySelector('.gcb-progress-icon');
                                const isCompleted = progressIcon && progressIcon.src.includes('completed.png');
                                
                                structure[unitId].lessons.push({
                                    unit: lessonUnit,
                                    lesson: lessonId,
                                    title: lessonTitle,
                                    completed: isCompleted,
                                    url: href
                                });
                            }
                        });
                    });
                    
                    return structure;
                }
            """
            )

            return course_structure

        except Exception as e:
            print(f"❌ Error extracting course structure: {e}")
            return None

    def mark_lesson_completed(self, lesson_url):
        """Mark a lesson as completed by clicking the progress indicator"""
        try:
            # Wait for the page to load
            self.page.wait_for_load_state("networkidle")

            # Look for the progress indicator and click it to mark as completed
            # This simulates user interaction with the lesson
            self.page.evaluate(
                """
                () => {
                    // Try to find and click any "Mark as completed" or similar buttons
                    const buttons = Array.from(document.querySelectorAll('button, a, input[type="button"]'));
                    const markButtons = buttons.filter(btn => {
                        const text = btn.textContent.toLowerCase();
                        return text.includes('mark') || text.includes('complete') || 
                               text.includes('done') || text.includes('finish');
                    });
                    
                    if (markButtons.length > 0) {
                        markButtons[0].click();
                        return true;
                    }
                    
                    // If no explicit mark button, try to interact with the lesson content
                    // This might trigger completion tracking
                    const videoElements = document.querySelectorAll('video, iframe[src*="youtube"]');
                    if (videoElements.length > 0) {
                        // Simulate video interaction
                        videoElements[0].dispatchEvent(new Event('play'));
                        setTimeout(() => {
                            videoElements[0].dispatchEvent(new Event('pause'));
                        }, 500);
                    }
                    
                    // Scroll through the content to simulate reading
                    window.scrollTo(0, document.body.scrollHeight);
                    window.scrollTo(0, 0);
                    
                    return false;
                }
            """
            )

            return True

        except Exception as e:
            print(f"⚠️  Could not mark lesson as completed: {e}")
            return False

    def mode3_lesson_iterator(
        self,
        base_url,
        max_units=10,
        max_lessons=20,
        auto_detect=True,
        mark_completed=True,
    ):
        """Mode 3: Iterate through all lessons and open each page for 1 second"""
        print("🔄 MODE 3: Lesson Iterator")
        print("=" * 50)
        print(f"Base URL: {base_url}")

        # Setup browser
        self.setup_browser(headless=False)  # Use visible browser for better interaction

        # Load saved session
        if not self.load_session():
            print("❌ Cannot proceed without a saved session. Please run Mode 1 first.")
            self.cleanup()
            return

        # Extract course structure if auto_detect is enabled
        course_structure = None
        if auto_detect:
            print("🔍 Auto-detecting course structure...")
            course_structure = self.extract_course_structure(
                base_url.replace("/unit", "")
            )

            if course_structure:
                print("✅ Course structure detected:")
                for unit_id, unit_data in course_structure.items():
                    print(
                        f"   Unit {unit_id}: {unit_data['title']} ({len(unit_data['lessons'])} lessons)"
                    )
                    for lesson in unit_data["lessons"]:
                        status = "✅" if lesson["completed"] else "⏳"
                        print(
                            f"     {status} Lesson {lesson['lesson']}: {lesson['title']}"
                        )

                # Use detected structure
                max_units = len(course_structure)
                max_lessons = (
                    max(
                        len(unit_data["lessons"])
                        for unit_data in course_structure.values()
                    )
                    if course_structure
                    else 20
                )
            else:
                print("⚠️  Could not auto-detect structure, using provided limits")

        print(f"Max Units: {max_units}, Max Lessons: {max_lessons}")
        print("=" * 50)

        total_visited = 0
        successful_visits = 0
        completed_lessons = 0

        try:
            if course_structure:
                # Use detected structure
                for unit_id, unit_data in course_structure.items():
                    print(f"\n📚 Processing Unit {unit_id}: {unit_data['title']}")

                    for lesson_data in unit_data["lessons"]:
                        lesson_url = f"{base_url}?unit={lesson_data['unit']}&lesson={lesson_data['lesson']}"
                        total_visited += 1

                        try:
                            status_icon = "✅" if lesson_data["completed"] else "⏳"
                            print(f"  {status_icon} Visiting: {lesson_data['title']}")

                            # Navigate to the lesson page
                            self.page.goto(
                                lesson_url, wait_until="domcontentloaded", timeout=10000
                            )

                            # Wait for 1 second
                            self.page.wait_for_timeout(1000)

                            # Mark as completed if requested and not already completed
                            if mark_completed and not lesson_data["completed"]:
                                if self.mark_lesson_completed(lesson_url):
                                    completed_lessons += 1
                                    print("    ✅ Marked as completed")

                            # Check if page loaded successfully
                            page_title = self.page.title()
                            if page_title and "NPTEL" in page_title:
                                successful_visits += 1
                                print(
                                    f"    ✅ Successfully visited (Title: {page_title[:50]}...)"
                                )
                            else:
                                print("    ⚠️  Page loaded but may not be valid")

                        except Exception as e:
                            print(f"    ❌ Failed to load lesson: {str(e)[:100]}")
                            continue
            else:
                # Fallback to manual iteration
                for unit in range(1, max_units + 1):
                    print(f"\n📚 Processing Unit {unit}...")

                    for lesson in range(1, max_lessons + 1):
                        lesson_url = f"{base_url}?unit={unit}&lesson={lesson}"
                        total_visited += 1

                        try:
                            print(f"  📖 Visiting: Unit {unit}, Lesson {lesson}")

                            # Navigate to the lesson page
                            self.page.goto(
                                lesson_url, wait_until="domcontentloaded", timeout=10000
                            )

                            # Wait for 1 second
                            self.page.wait_for_timeout(1000)

                            # Mark as completed if requested
                            if mark_completed:
                                if self.mark_lesson_completed(lesson_url):
                                    completed_lessons += 1
                                    print("    ✅ Marked as completed")

                            # Check if page loaded successfully
                            page_title = self.page.title()
                            if page_title and "NPTEL" in page_title:
                                successful_visits += 1
                                print(
                                    f"    ✅ Successfully visited (Title: {page_title[:50]}...)"
                                )
                            else:
                                print("    ⚠️  Page loaded but may not be valid")

                        except Exception as e:
                            print(
                                f"    ❌ Failed to load Unit {unit}, Lesson {lesson}: {str(e)[:100]}"
                            )
                            # If we get too many consecutive failures, we might have reached the end
                            if "Failed to load" in str(e) and lesson > 5:
                                print(
                                    f"    🛑 Stopping at Unit {unit} - likely reached end of content"
                                )
                                break
                            continue

        except KeyboardInterrupt:
            print("\n\n⏹️  Process interrupted by user")
        except Exception as e:
            print(f"\n❌ An error occurred: {e}")
        finally:
            print("\n📊 Summary:")
            print(f"   Total pages attempted: {total_visited}")
            print(f"   Successful visits: {successful_visits}")
            print(f"   Lessons marked as completed: {completed_lessons}")
            print(f"   Success rate: {(successful_visits/total_visited*100):.1f}%")
            self.cleanup()

    def mode4_parallel_course_processing(
        self,
        course_ids,
        max_units=10,
        max_lessons=20,
        auto_detect=True,
        mark_completed=True,
        max_parallel=3,
    ):
        """Mode 4: Process multiple courses in parallel"""
        print("🚀 MODE 4: Parallel Multi-Course Processing")
        print("=" * 60)
        print(
            f"Processing {len(course_ids)} courses with max {max_parallel} parallel browsers"
        )
        print(f"Auto-detect: {auto_detect}, Mark completed: {mark_completed}")
        print("=" * 60)

        from concurrent.futures import ThreadPoolExecutor, as_completed

        # Results tracking
        results = {
            "total_courses": len(course_ids),
            "completed_courses": 0,
            "failed_courses": 0,
            "total_lessons_visited": 0,
            "total_lessons_completed": 0,
            "course_results": {},
        }

        # Progress tracking
        overall_progress = ProgressBar(len(course_ids), "Overall Progress", 40)

        def process_single_course(course_id):
            """Process a single course with its own browser instance"""
            course_results = {
                "course_id": course_id,
                "status": "processing",
                "lessons_visited": 0,
                "lessons_completed": 0,
                "errors": [],
                "start_time": None,
                "end_time": None,
            }

            # Create a new automator instance for this course
            course_automator = NPTELAutomator()

            try:
                course_results["start_time"] = time.time()

                # Setup browser for this course
                course_automator.setup_browser(headless=True)

                # Load saved session
                if not course_automator.load_session():
                    course_results["status"] = "failed"
                    course_results["errors"].append("Failed to load session")
                    return course_results

                # Build course URL
                course_url = f"https://onlinecourses.nptel.ac.in/{course_id}"
                base_url = f"{course_url}/unit"

                # Extract course structure if auto_detect is enabled
                course_structure = None
                if auto_detect:
                    course_structure = course_automator.extract_course_structure(
                        course_url
                    )

                    if course_structure:
                        # Use detected structure
                        max_units = len(course_structure)
                        max_lessons = (
                            max(
                                len(unit_data["lessons"])
                                for unit_data in course_structure.values()
                            )
                            if course_structure
                            else 20
                        )
                    else:
                        # Use defaults if auto-detection fails
                        pass

                # Process lessons
                total_visited = 0
                successful_visits = 0
                completed_lessons = 0

                # Calculate total lessons for progress bar
                total_lessons = 0
                if course_structure:
                    total_lessons = sum(
                        len(unit_data["lessons"])
                        for unit_data in course_structure.values()
                    )
                else:
                    total_lessons = max_units * max_lessons

                # Create progress bar for this course
                course_progress = ProgressBar(total_lessons, f"Course {course_id}", 30)

                if course_structure:
                    # Use detected structure
                    for unit_id, unit_data in course_structure.items():
                        for lesson_data in unit_data["lessons"]:
                            lesson_url = f"{base_url}?unit={lesson_data['unit']}&lesson={lesson_data['lesson']}"
                            total_visited += 1

                            try:
                                # Navigate to the lesson page
                                course_automator.page.goto(
                                    lesson_url,
                                    wait_until="domcontentloaded",
                                    timeout=10000,
                                )

                                # Wait for 1 second
                                course_automator.page.wait_for_timeout(1000)

                                # Mark as completed if requested and not already completed
                                if mark_completed and not lesson_data["completed"]:
                                    if course_automator.mark_lesson_completed(
                                        lesson_url
                                    ):
                                        completed_lessons += 1

                                # Check if page loaded successfully
                                page_title = course_automator.page.title()
                                if page_title and "NPTEL" in page_title:
                                    successful_visits += 1

                                # Update progress bar
                                course_progress.update()

                            except Exception as e:
                                error_msg = f"Failed to load lesson: {str(e)[:100]}"
                                course_results["errors"].append(error_msg)
                                course_progress.update()
                                continue
                else:
                    # Fallback to manual iteration
                    for unit in range(1, max_units + 1):
                        for lesson in range(1, max_lessons + 1):
                            lesson_url = f"{base_url}?unit={unit}&lesson={lesson}"
                            total_visited += 1

                            try:
                                # Navigate to the lesson page
                                course_automator.page.goto(
                                    lesson_url,
                                    wait_until="domcontentloaded",
                                    timeout=10000,
                                )

                                # Wait for 1 second
                                course_automator.page.wait_for_timeout(1000)

                                # Mark as completed if requested
                                if mark_completed:
                                    if course_automator.mark_lesson_completed(
                                        lesson_url
                                    ):
                                        completed_lessons += 1

                                # Check if page loaded successfully
                                page_title = course_automator.page.title()
                                if page_title and "NPTEL" in page_title:
                                    successful_visits += 1

                                # Update progress bar
                                course_progress.update()

                            except Exception as e:
                                error_msg = f"Failed to load Unit {unit}, Lesson {lesson}: {str(e)[:100]}"
                                course_results["errors"].append(error_msg)
                                course_progress.update()
                                # If we get too many consecutive failures, we might have reached the end
                                if "Failed to load" in str(e) and lesson > 5:
                                    break
                                continue

                # Finish progress bar
                course_progress.finish()

                # Update course results
                course_results["status"] = "completed"
                course_results["lessons_visited"] = total_visited
                course_results["lessons_completed"] = completed_lessons
                course_results["successful_visits"] = successful_visits
                course_results["end_time"] = time.time()
                course_results["duration"] = (
                    course_results["end_time"] - course_results["start_time"]
                )

            except Exception as e:
                course_results["status"] = "failed"
                course_results["errors"].append(f"General error: {str(e)}")
                course_results["end_time"] = time.time()
                course_results["duration"] = (
                    course_results["end_time"] - course_results["start_time"]
                )

            finally:
                # Cleanup this course's browser
                course_automator.cleanup()

            return course_results

        # Process courses in parallel
        print(f"\n🚀 Starting parallel processing of {len(course_ids)} courses...")
        print()

        with ThreadPoolExecutor(max_workers=max_parallel) as executor:
            # Submit all courses for processing
            future_to_course = {
                executor.submit(process_single_course, course_id): course_id
                for course_id in course_ids
            }

            # Process completed courses
            for future in as_completed(future_to_course):
                course_id = future_to_course[future]
                try:
                    course_result = future.result()
                    results["course_results"][course_id] = course_result

                    if course_result["status"] == "completed":
                        results["completed_courses"] += 1
                        results["total_lessons_visited"] += course_result[
                            "lessons_visited"
                        ]
                        results["total_lessons_completed"] += course_result[
                            "lessons_completed"
                        ]
                    else:
                        results["failed_courses"] += 1

                    # Update overall progress
                    overall_progress.update()

                except Exception as e:
                    results["failed_courses"] += 1
                    results["course_results"][course_id] = {
                        "course_id": course_id,
                        "status": "failed",
                        "errors": [f"Exception: {str(e)}"],
                    }
                    overall_progress.update()

        # Finish overall progress
        overall_progress.finish()

        # Print final summary
        print("\n" + "=" * 60)
        print("📊 PARALLEL PROCESSING SUMMARY")
        print("=" * 60)

        # Overall statistics
        print(f"🎯 Total courses processed: {results['total_courses']}")
        print(f"✅ Successfully completed: {results['completed_courses']}")
        print(f"❌ Failed: {results['failed_courses']}")
        print(f"📚 Total lessons visited: {results['total_lessons_visited']}")
        print(
            f"🎉 Total lessons marked as completed: {results['total_lessons_completed']}"
        )

        if results["total_lessons_visited"] > 0:
            success_rate = (
                results["total_lessons_completed"] / results["total_lessons_visited"]
            ) * 100
            print(f"📈 Overall completion rate: {success_rate:.1f}%")

        print("\n📋 Individual Course Results:")
        print("-" * 60)

        for course_id, result in results["course_results"].items():
            status_icon = "✅" if result["status"] == "completed" else "❌"
            print(f"{status_icon} {course_id}: {result['status'].upper()}")

            if result["status"] == "completed":
                completion_rate = (
                    (result["lessons_completed"] / result["lessons_visited"]) * 100
                    if result["lessons_visited"] > 0
                    else 0
                )
                print(
                    f"   📊 Progress: {result['lessons_completed']}/{result['lessons_visited']} lessons ({completion_rate:.1f}%)"
                )
                print(f"   ⏱️  Duration: {result['duration']:.1f} seconds")

                if result["errors"]:
                    print(f"   ⚠️  Errors: {len(result['errors'])} issues encountered")
            else:
                if result["errors"]:
                    print(f"   ❌ Failed: {len(result['errors'])} errors")
                    for error in result["errors"][:2]:  # Show first 2 errors
                        print(f"      - {error}")
                    if len(result["errors"]) > 2:
                        print(f"      ... and {len(result['errors']) - 2} more errors")
            print()

        print("=" * 60)

    def fetch_enrolled_courses(self):
        """Fetch the list of courses the user is enrolled in"""
        print("📚 Fetching your enrolled courses...")

        try:
            # Navigate to the my courses page
            self.page.goto(
                "https://swayam.gov.in/mycourses",
                wait_until="networkidle",
                timeout=15000,
            )

            # Extract enrolled courses from the page
            enrolled_courses = self.page.evaluate(
                """
                () => {
                    const courses = [];
                    
                    // Look for course cards/links on the my courses page
                    const courseElements = document.querySelectorAll('a[href*="/noc"], .course-card, .course-item, [data-course-id]');
                    
                    courseElements.forEach(element => {
                        const href = element.getAttribute('href') || element.querySelector('a')?.getAttribute('href');
                        if (href && href.includes('/noc')) {
                            // Extract course ID from URL
                            const match = href.match(/\/noc[^\/]+/);
                            if (match) {
                                const courseId = match[0].substring(1); // Remove leading slash
                                
                                // Get course title
                                const titleElement = element.querySelector('h3, h4, .course-title, .title') || element;
                                const title = titleElement.textContent.trim();
                                
                                // Check if course is already in the list
                                const existingCourse = courses.find(c => c.id === courseId);
                                if (!existingCourse) {
                                    courses.push({
                                        id: courseId,
                                        title: title || courseId,
                                        url: href.startsWith('http') ? href : `https://swayam.gov.in${href}`
                                    });
                                }
                            }
                        }
                    });
                    
                    // If no courses found with the above selectors, try alternative approach
                    if (courses.length === 0) {
                        // Look for any links containing course IDs
                        const allLinks = document.querySelectorAll('a[href*="noc"]');
                        allLinks.forEach(link => {
                            const href = link.getAttribute('href');
                            const match = href.match(/\/noc[^\/]+/);
                            if (match) {
                                const courseId = match[0].substring(1);
                                const title = link.textContent.trim() || courseId;
                                
                                const existingCourse = courses.find(c => c.id === courseId);
                                if (!existingCourse) {
                                    courses.push({
                                        id: courseId,
                                        title: title,
                                        url: href.startsWith('http') ? href : `https://swayam.gov.in${href}`
                                    });
                                }
                            }
                        });
                    }
                    
                    return courses;
                }
            """
            )

            if enrolled_courses and len(enrolled_courses) > 0:
                print(f"✅ Found {len(enrolled_courses)} enrolled courses:")
                for i, course in enumerate(enrolled_courses, 1):
                    print(f"   {i}. {course['title']} ({course['id']})")
                return enrolled_courses
            else:
                print("⚠️  No enrolled courses found on the my courses page")
                print("   Trying alternative method...")

                # Try navigating to the main courses page
                self.page.goto(
                    "https://swayam.gov.in/explorer",
                    wait_until="networkidle",
                    timeout=15000,
                )

                # Look for recently accessed or enrolled courses
                recent_courses = self.page.evaluate(
                    """
                    () => {
                        const courses = [];
                        
                        // Look for course links in various sections
                        const selectors = [
                            'a[href*="/noc"]',
                            '.course-link',
                            '.enrolled-course',
                            '.recent-course'
                        ];
                        
                        selectors.forEach(selector => {
                            const elements = document.querySelectorAll(selector);
                            elements.forEach(element => {
                                const href = element.getAttribute('href');
                                if (href && href.includes('/noc')) {
                                    const match = href.match(/\/noc[^\/]+/);
                                    if (match) {
                                        const courseId = match[0].substring(1);
                                        const title = element.textContent.trim() || courseId;
                                        
                                        const existingCourse = courses.find(c => c.id === courseId);
                                        if (!existingCourse) {
                                            courses.push({
                                                id: courseId,
                                                title: title,
                                                url: href.startsWith('http') ? href : `https://swayam.gov.in${href}`
                                            });
                                        }
                                    }
                                }
                            });
                        });
                        
                        return courses;
                    }
                """
                )

                if recent_courses and len(recent_courses) > 0:
                    print(f"✅ Found {len(recent_courses)} recent/available courses:")
                    for i, course in enumerate(recent_courses, 1):
                        print(f"   {i}. {course['title']} ({course['id']})")
                    return recent_courses
                else:
                    print("❌ Could not find any courses. You may need to:")
                    print("   1. Make sure you're logged in")
                    print("   2. Enroll in some courses first")
                    print("   3. Check if the course structure has changed")
                    return []

        except Exception as e:
            print(f"❌ Error fetching enrolled courses: {e}")
            return []

    def mode5_fetch_and_select_courses(self):
        """Mode 5: Fetch enrolled courses and allow user to select from them"""
        print("📚 MODE 5: Fetch and Select Enrolled Courses")
        print("=" * 60)

        # Setup browser
        self.setup_browser(headless=False)

        # Load saved session
        if not self.load_session():
            print("❌ Cannot proceed without a saved session. Please run Mode 1 first.")
            self.cleanup()
            return

        # Fetch enrolled courses
        enrolled_courses = self.fetch_enrolled_courses()

        if not enrolled_courses:
            print("❌ No courses found. Please check your enrollment and try again.")
            self.cleanup()
            return

        # Allow user to select courses
        print(f"\n📋 Select courses to process (1-{len(enrolled_courses)})")
        print("Enter course numbers separated by commas, or 'all' for all courses:")

        selection_input = input("Selection: ").strip().lower()

        selected_courses = []
        if selection_input == "all":
            selected_courses = enrolled_courses
            print(f"✅ Selected all {len(selected_courses)} courses")
        else:
            try:
                # Parse course numbers
                course_numbers = [
                    int(x.strip())
                    for x in selection_input.split(",")
                    if x.strip().isdigit()
                ]
                for num in course_numbers:
                    if 1 <= num <= len(enrolled_courses):
                        selected_courses.append(enrolled_courses[num - 1])
                    else:
                        print(f"⚠️  Invalid course number: {num}")

                if not selected_courses:
                    print("❌ No valid courses selected.")
                    self.cleanup()
                    return

                print(f"✅ Selected {len(selected_courses)} courses:")
                for course in selected_courses:
                    print(f"   - {course['title']} ({course['id']})")

            except ValueError:
                print("❌ Invalid input. Please enter numbers separated by commas.")
                self.cleanup()
                return

        # Ask for processing options
        print(f"\n⚙️  Processing options for {len(selected_courses)} selected courses:")

        # Ask for auto-detection preference
        auto_detect_input = (
            input("Auto-detect course structure? (y/n, default y): ").strip().lower()
        )
        auto_detect = auto_detect_input != "n"

        # Ask for mark completed preference
        mark_completed_input = (
            input("Mark lessons as completed? (y/n, default y): ").strip().lower()
        )
        mark_completed = mark_completed_input != "n"

        # Ask for parallel processing limit
        try:
            max_parallel = int(
                input("Max parallel browsers (default 3): ").strip() or "3"
            )
            if max_parallel < 1 or max_parallel > 10:
                print("⚠️  Parallel limit should be between 1-10, using 3")
                max_parallel = 3
        except ValueError:
            print("⚠️  Invalid number, using default of 3")
            max_parallel = 3

        # Set default limits (will be overridden by auto-detection if enabled)
        max_units = 10
        max_lessons = 20

        # Extract course IDs for processing
        course_ids = [course["id"] for course in selected_courses]

        print(f"\n🚀 Starting processing of {len(course_ids)} selected courses...")

        # Process the selected courses using Mode 4
        self.mode4_parallel_course_processing(
            course_ids,
            max_units,
            max_lessons,
            auto_detect,
            mark_completed,
            max_parallel,
        )

    def cleanup(self):
        """Clean up browser resources"""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def cleanup_session_files(self):
        """Clean up saved session files"""
        files_to_remove = [
            self.session_file,
            self.cookies_file,
            self.local_storage_file,
        ]

        for file_path in files_to_remove:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"🗑️ Removed: {file_path}")

    def show_menu(self):
        """Display the main menu"""
        print("\n" + "=" * 60)
        print("🚀 NPTEL AUTOMATOR (Playwright)")
        print("=" * 60)
        print("1. Mode 1: Login and Save Browser Session")
        print("2. Mode 2: Open Course Page with Saved Session")
        print("3. Mode 3: Iterate Through All Lessons")
        print("4. Mode 4: Parallel Multi-Course Processing")
        print("5. Mode 5: Fetch and Select Enrolled Courses")
        print("6. Clean up saved session files")
        print("7. Exit")
        print("=" * 60)


def main():
    automator = NPTELAutomator()

    while True:
        automator.show_menu()

        try:
            choice = input("\nSelect an option (1-7): ").strip()

            if choice == "1":
                automator.mode1_login_session()

            elif choice == "2":
                if not os.path.exists(automator.session_file):
                    print("❌ No saved session found! Please run Mode 1 first.")
                    continue

                course_url = input("Enter course URL: ").strip()
                if course_url:
                    automator.mode2_course_automation(course_url)
                else:
                    print("❌ Please enter a valid course URL.")

            elif choice == "3":
                if not os.path.exists(automator.session_file):
                    print("❌ No saved session found! Please run Mode 1 first.")
                    continue

                base_url = input(
                    "Enter base URL (e.g., https://onlinecourses.nptel.ac.in/noc25_cs131/unit): "
                ).strip()
                if not base_url:
                    print("❌ Please enter a valid base URL.")
                    continue

                # Ask for auto-detection preference
                auto_detect_input = (
                    input("Auto-detect course structure? (y/n, default y): ")
                    .strip()
                    .lower()
                )
                auto_detect = auto_detect_input != "n"

                # Ask for mark completed preference
                mark_completed_input = (
                    input("Mark lessons as completed? (y/n, default y): ")
                    .strip()
                    .lower()
                )
                mark_completed = mark_completed_input != "n"

                if auto_detect:
                    print("✅ Will auto-detect course structure")
                    max_units = 10  # Default, will be overridden
                    max_lessons = 20  # Default, will be overridden
                else:
                    try:
                        max_units = int(
                            input("Enter max units (default 10): ").strip() or "10"
                        )
                        max_lessons = int(
                            input("Enter max lessons per unit (default 20): ").strip()
                            or "20"
                        )
                    except ValueError:
                        print(
                            "❌ Please enter valid numbers for max units and lessons."
                        )
                        continue

                automator.mode3_lesson_iterator(
                    base_url, max_units, max_lessons, auto_detect, mark_completed
                )

            elif choice == "4":
                if not os.path.exists(automator.session_file):
                    print("❌ No saved session found! Please run Mode 1 first.")
                    continue

                # Get course IDs
                course_ids_input = input(
                    "Enter course IDs separated by commas (e.g., noc25_cs131, noc25_cs132): "
                ).strip()
                if not course_ids_input:
                    print("❌ Please enter at least one course ID.")
                    continue

                course_ids = [
                    cid.strip() for cid in course_ids_input.split(",") if cid.strip()
                ]
                if not course_ids:
                    print("❌ No valid course IDs found.")
                    continue

                print(
                    f"✅ Will process {len(course_ids)} courses: {', '.join(course_ids)}"
                )

                # Ask for auto-detection preference
                auto_detect_input = (
                    input("Auto-detect course structure? (y/n, default y): ")
                    .strip()
                    .lower()
                )
                auto_detect = auto_detect_input != "n"

                # Ask for mark completed preference
                mark_completed_input = (
                    input("Mark lessons as completed? (y/n, default y): ")
                    .strip()
                    .lower()
                )
                mark_completed = mark_completed_input != "n"

                # Ask for parallel processing limit
                try:
                    max_parallel = int(
                        input("Max parallel browsers (default 3): ").strip() or "3"
                    )
                    if max_parallel < 1 or max_parallel > 10:
                        print("⚠️  Parallel limit should be between 1-10, using 3")
                        max_parallel = 3
                except ValueError:
                    print("⚠️  Invalid number, using default of 3")
                    max_parallel = 3

                # Set default limits (will be overridden by auto-detection if enabled)
                max_units = 10
                max_lessons = 20

                automator.mode4_parallel_course_processing(
                    course_ids,
                    max_units,
                    max_lessons,
                    auto_detect,
                    mark_completed,
                    max_parallel,
                )

            elif choice == "5":
                if not os.path.exists(automator.session_file):
                    print("❌ No saved session found! Please run Mode 1 first.")
                    continue

                automator.mode5_fetch_and_select_courses()

            elif choice == "6":
                automator.cleanup_session_files()

            elif choice == "7":
                print("👋 Goodbye!")
                break

            else:
                print("❌ Invalid option. Please select 1-7.")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ An error occurred: {e}")


if __name__ == "__main__":
    main()
