# 🚀 NPTEL Automator (Playwright)

A powerful Python automation tool for NPTEL courses using Playwright. Automatically mark lessons as completed, process multiple courses in parallel, and track your progress with beautiful visual feedback.

## ✨ Features

### 🔐 **Session Management**

- **Mode 1**: Login and save browser session (cookies, localStorage, session data)
- **Persistent sessions**: No need to login repeatedly
- **Cross-platform**: Works on Windows, macOS, and Linux

### 📚 **Course Automation**

- **Mode 2**: Open course pages with saved session
- **Mode 3**: Iterate through all lessons with auto-detection
- **Smart completion marking**: Automatically mark lessons as completed
- **Progress tracking**: Real-time progress bars with ETA

### 🚀 **Advanced Features**

- **Mode 4**: Parallel multi-course processing (up to 10 courses simultaneously)
- **Mode 5**: Fetch and select enrolled courses automatically
- **Auto-detection**: Automatically discover course structure and lesson count
- **Visual feedback**: Beautiful progress bars with time estimates
- **Error handling**: Robust error handling with detailed reporting

## 🎯 Key Benefits

- **Massive time savings**: Process multiple courses simultaneously
- **No manual work**: Automatically detects and processes all lessons
- **Visual progress**: See exactly how much work is done and remaining
- **Smart automation**: Respects already completed lessons
- **Professional output**: Clean, organized results with detailed statistics

## 📋 Prerequisites

- Python 3.7+
- Google Chrome browser
- Internet connection

## 🛠️ Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers:**

   ```bash
   playwright install chromium
   ```

## 🚀 Usage

Run the application:

```bash
python app.py
```

### Mode 1: Login and Save Session

**First time setup - required for all other modes**

1. Select option `1` from the menu
2. A Chrome browser will open with the NPTEL website
3. Login to your NPTEL account manually
4. Navigate to any page you want to start from
5. Return to the terminal and press Enter to save the session
6. The browser session will be saved locally for future use

### Mode 2: Open Course Page

**Simple course page opening with saved session**

1. Select option `2` from the menu
2. Enter the course URL when prompted
3. The browser will open with your saved session and navigate to the course page
4. You can interact with the page normally

### Mode 3: Single Course Automation

**Process all lessons in a single course**

1. Select option `3` from the menu
2. Enter the base URL (e.g., `https://onlinecourses.nptel.ac.in/noc25_cs131/unit`)
3. Choose auto-detection (recommended) or manual limits
4. Enable completion marking to mark lessons as done
5. Watch the progress bar as it processes all lessons

### Mode 4: Parallel Multi-Course Processing

**Process multiple courses simultaneously**

1. Select option `4` from the menu
2. Enter course IDs separated by commas (e.g., `noc25_cs131, noc25_cs132`)
3. Configure processing options (auto-detect, completion marking, parallelism)
4. Watch multiple progress bars as courses are processed in parallel

### Mode 5: Fetch and Select Enrolled Courses

**Automatically discover and process your enrolled courses**

1. Select option `5` from the menu
2. The system will automatically fetch your enrolled courses
3. Select specific courses or choose "all" to process everything
4. Configure processing options
5. Watch as all selected courses are processed automatically

### Other Options

- **Option 6**: Clean up saved session files
- **Option 7**: Exit the application

## 📊 Example Output

### Progress Bars During Processing:

```
🚀 Starting parallel processing of 8 courses...

Overall Progress: [████████████████████████████████████████] 100.0% (8/8) | 4m 32s | ETA: 0s
Course noc25_cs131: [████████████████████████████████████████] 100.0% (15/15) | 2m 34s | ETA: 0s
Course noc25_ee181: [████████████████████████████████████████] 100.0% (38/38) | 3m 31s | ETA: 0s
```

### Final Summary:

```
============================================================
📊 PARALLEL PROCESSING SUMMARY
============================================================
🎯 Total courses processed: 8
✅ Successfully completed: 8
❌ Failed: 0
📚 Total lessons visited: 262
🎉 Total lessons marked as completed: 236
📈 Overall completion rate: 90.1%

📋 Individual Course Results:
------------------------------------------------------------
✅ noc25_cs131: COMPLETED
   📊 Progress: 11/15 lessons (73.3%)
   ⏱️  Duration: 154.6 seconds
   ⚠️  Errors: 2 issues encountered

✅ noc25_ee181: COMPLETED
   📊 Progress: 37/38 lessons (97.4%)
   ⏱️  Duration: 211.9 seconds
   ⚠️  Errors: 1 issues encountered
============================================================
```

## 📁 File Structure

```
nptel-automator/
├── app.py                    # Main application
├── requirements.txt          # Python dependencies
├── README.md                # This file
├── browser_session.pkl      # Saved session data (created after Mode 1)
├── cookies.json             # Saved cookies (created after Mode 1)
└── local_storage.json       # Saved localStorage (created after Mode 1)
```

## 🔧 Configuration Options

### Auto-Detection

- **Enabled by default**: Automatically discovers course structure
- **Fallback mode**: Manual unit/lesson limits if auto-detection fails
- **Smart parsing**: Extracts lesson titles and completion status

### Parallel Processing

- **Configurable parallelism**: 1-10 parallel browsers (default: 3)
- **Resource management**: Each course gets its own browser instance
- **Automatic cleanup**: Proper resource cleanup after processing

### Completion Marking

- **Smart interaction**: Simulates user interaction to mark lessons complete
- **Respects existing**: Won't re-mark already completed lessons
- **Multiple strategies**: Video interaction, scrolling, button clicking

## 🚨 Troubleshooting

### Session Issues

If modes don't work:

1. **Run Mode 1 again** to create a fresh session
2. **Make sure you're logged in** before saving the session
3. **Check session files** were created successfully
4. **Clean up and restart** if needed

### Browser Issues

If Playwright fails:

1. **Reinstall browsers**:

   ```bash
   playwright install chromium
   ```

2. **Check Chrome installation**:
   - Make sure Google Chrome is installed
   - Try updating Chrome to the latest version

### Performance Issues

If processing is slow:

1. **Reduce parallel browsers** (try 2-3 instead of 8)
2. **Check internet connection** - faster connection = faster processing
3. **Close other applications** to free up system resources

### Error Handling

The system handles errors gracefully:

- **Timeout errors**: Automatically retries and continues
- **Network issues**: Logs errors and continues with other lessons
- **Invalid pages**: Skips problematic lessons and reports issues

## 🔒 Security Notes

- **Session files contain sensitive login information**
- **Keep these files secure** and don't share them
- **Use option 6** to clean up session files when done
- **Consider using a dedicated browser profile** for automation

## 🎯 Use Cases

### For Students

- **Bulk course completion**: Process multiple courses quickly
- **Progress tracking**: See completion rates and time estimates
- **Time management**: Automate repetitive tasks

### For Educators

- **Course testing**: Verify course structure and accessibility
- **Bulk operations**: Process multiple courses for testing
- **Progress monitoring**: Track student completion patterns

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

### Development Setup

1. **Clone the repository**
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Install Playwright**: `playwright install chromium`
4. **Run tests**: `python app.py`

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **NPTEL** for providing excellent online courses
- **Playwright** for powerful browser automation
- **Python community** for amazing libraries and tools

---

**⚠️ Disclaimer**: This tool is for educational purposes. Please respect NPTEL's terms of service and use responsibly.
