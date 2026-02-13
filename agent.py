import os
import subprocess
import webbrowser
import pyautogui
import pywhatkit
from pathlib import Path
import time
import re

class ComputerControlAgent:
    def __init__(self):
        self.allowed_dirs = [str(Path.home() / "Desktop"), str(Path.home() / "Documents")]
        self.system_dirs = ["C:\\Windows", "C:\\Program Files", "/etc", "/usr", "/bin"]
        
        self.app_keywords = {
            "notepad": ["notepad", "text editor", "note pad"],
            "calculator": ["calculator", "calc", "calculate"],
            "paint": ["paint", "drawing", "draw"],
            "chrome": ["chrome", "google chrome", "browser"],
            "edge": ["edge", "microsoft edge"],
            "explorer": ["explorer", "file explorer", "files", "folder"],
            "cmd": ["cmd", "command prompt", "terminal"],
            "vscode": ["vscode", "visual studio code", "code editor"],
            "whatsapp": ["whatsapp", "whats app", "wa"],
            "tiktok": ["tiktok", "tik tok"],
            "instagram": ["instagram", "insta", "ig"],
            "linkedin": ["linkedin", "linked in"]
        }
    
    def execute_command(self, user_input):
        if not user_input or not user_input.strip():
            return "No command received."
        
        intent, extracted_data = self._identify_intent(user_input)
        steps = self._break_into_steps(intent, user_input, extracted_data)
        
        if not self._validate_steps(steps):
            return "⛔ Command not permitted. Operation involves restricted actions."
        
        if self._is_destructive(steps):
            confirm = input(f"⚠️  This action is destructive: {user_input}\nConfirm? (yes/no): ")
            if confirm.lower() != "yes":
                return "❌ Operation cancelled by user."
        
        return self._execute_steps(steps, extracted_data)
    
    def _identify_intent(self, command):
        cmd = command.lower().strip()
        extracted_data = {}
        
        # WhatsApp message - improved parsing
        if "whatsapp" in cmd or "whats app" in cmd or "wa" in cmd:
            if "to" in cmd and ("message" in cmd or "msg" in cmd or "send" in cmd):
                # Extract contact and message
                match = re.search(r'to\s+([^message]+?)\s+(message|msg|send)\s+(.+)', cmd)
                if match:
                    extracted_data["contact"] = match.group(1).strip()
                    extracted_data["message"] = match.group(3).strip()
                    return "whatsapp_message", extracted_data
            return "open_app", {"app": "whatsapp"}
        
        # TikTok search
        if "tiktok" in cmd or "tik tok" in cmd:
            query = re.sub(r'(tiktok|tik tok|search|find)', '', cmd).strip()
            extracted_data["query"] = query
            extracted_data["platform"] = "tiktok"
            return "web_search", extracted_data
        
        # Instagram search
        if "instagram" in cmd or "insta" in cmd or "ig" in cmd:
            if "search" in cmd or "find" in cmd:
                query = re.sub(r'(instagram|insta|ig|search|find|for)', '', cmd).strip()
                extracted_data["query"] = query
                extracted_data["platform"] = "instagram"
                return "web_search", extracted_data
            return "open_app", {"app": "instagram"}
        
        # LinkedIn search
        if "linkedin" in cmd or "linked in" in cmd:
            if "search" in cmd or "find" in cmd:
                query = re.sub(r'(linkedin|linked in|search|find|for)', '', cmd).strip()
                extracted_data["query"] = query
                extracted_data["platform"] = "linkedin"
                return "web_search", extracted_data
            return "open_app", {"app": "linkedin"}
        
        # YouTube search
        if any(word in cmd for word in ["youtube", "yt", "video"]):
            query = re.sub(r'(youtube|yt|video|on|search|watch|play|find)', '', cmd).strip()
            extracted_data["query"] = query
            extracted_data["platform"] = "youtube"
            return "web_search", extracted_data
        
        # Google search
        if any(word in cmd for word in ["search", "google", "browse", "look up", "find online"]):
            query = re.sub(r'(search|google|browse|look up|find online|for|about|on)', '', cmd).strip()
            extracted_data["query"] = query
            extracted_data["platform"] = "google"
            return "web_search", extracted_data
        
        # Open website
        if any(word in cmd for word in ["open website", "go to", "visit"]):
            url = re.sub(r'(open website|go to|visit|site)', '', cmd).strip()
            extracted_data["url"] = url
            return "open_website", extracted_data
        
        # Open/Launch applications
        if any(word in cmd for word in ["open", "launch", "start", "run"]):
            for app, keywords in self.app_keywords.items():
                if any(kw in cmd for kw in keywords):
                    extracted_data["app"] = app
                    return "open_app", extracted_data
            return "open_app", extracted_data
        
        # Type text
        if any(word in cmd for word in ["type", "write", "enter text"]):
            text = re.sub(r'(type|write|enter text|the text|the word)', '', cmd).strip()
            extracted_data["text"] = text
            return "type_text", extracted_data
        
        # Screenshot
        if any(word in cmd for word in ["screenshot", "screen shot", "capture screen", "take picture"]):
            return "screenshot", extracted_data
        
        # Click
        if "click" in cmd:
            return "click", extracted_data
        
        # Scroll
        if "scroll" in cmd:
            if "up" in cmd:
                extracted_data["direction"] = "up"
            elif "down" in cmd:
                extracted_data["direction"] = "down"
            return "scroll", extracted_data
        
        # Press key
        if "press" in cmd:
            key = re.sub(r'(press|key|button)', '', cmd).strip()
            extracted_data["key"] = key
            return "press_key", extracted_data
        
        # Create file/folder
        if "create" in cmd or "make" in cmd:
            if "folder" in cmd or "directory" in cmd:
                return "create_folder", extracted_data
            elif "file" in cmd:
                return "create_file", extracted_data
        
        # Delete
        if any(word in cmd for word in ["delete", "remove", "erase"]):
            return "delete", extracted_data
        
        return "unknown", extracted_data
    
    def _break_into_steps(self, intent, command, extracted_data):
        return [{"intent": intent, "command": command, "data": extracted_data}]
    
    def _validate_steps(self, steps):
        for step in steps:
            if "sudo" in step["command"] or "admin" in step["command"]:
                return False
            if any(sys_dir in step["command"] for sys_dir in self.system_dirs):
                return False
        return True
    
    def _is_destructive(self, steps):
        destructive_keywords = ["delete", "remove", "rm ", "del "]
        return any(kw in step["command"].lower() for step in steps for kw in destructive_keywords)
    
    def _execute_steps(self, steps, extracted_data):
        results = []
        for step in steps:
            intent = step["intent"]
            command = step["command"]
            data = step["data"]
            
            try:
                if intent == "open_app":
                    result = self._open_application(command, data)
                elif intent == "create_file":
                    result = self._create_file(command)
                elif intent == "web_search":
                    result = self._web_search(command, data)
                elif intent == "delete":
                    result = self._delete_item(command)
                elif intent == "type_text":
                    result = self._type_text(command, data)
                elif intent == "click":
                    result = self._click_action(command)
                elif intent == "screenshot":
                    result = self._take_screenshot()
                elif intent == "scroll":
                    result = self._scroll(data)
                elif intent == "press_key":
                    result = self._press_key(data)
                elif intent == "open_website":
                    result = self._open_website(data)
                elif intent == "whatsapp_message":
                    result = self._send_whatsapp(data)
                else:
                    result = self._suggest_commands()
                
                results.append(result)
            except Exception as e:
                results.append(f"❌ Error: {str(e)}")
        
        return "\n".join(results)
    
    def _open_application(self, command, data):
        app_name = data.get("app")
        
        # Handle Chrome specially
        if app_name == "chrome" or "chrome" in command.lower():
            webbrowser.open("http://www.google.com")
            return "✅ Opened Chrome"
        
        # Handle web apps
        web_apps = {
            "whatsapp": "https://web.whatsapp.com",
            "tiktok": "https://www.tiktok.com",
            "instagram": "https://www.instagram.com",
            "linkedin": "https://www.linkedin.com"
        }
        
        if app_name in web_apps:
            webbrowser.open(web_apps[app_name])
            return f"✅ Opened {app_name.title()}"
        
        for app, url in web_apps.items():
            if app in command.lower():
                webbrowser.open(url)
                return f"✅ Opened {app.title()}"
        
        # Handle desktop apps
        desktop_apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe",
            "edge": "msedge.exe",
            "explorer": "explorer.exe",
            "cmd": "cmd.exe"
        }
        
        if app_name in desktop_apps:
            try:
                subprocess.Popen([desktop_apps[app_name]])
                return f"✅ Opened {app_name.title()}"
            except Exception as e:
                return f"❌ Could not open {app_name}: {str(e)}"
        
        for app, exe in desktop_apps.items():
            if app in command.lower():
                try:
                    subprocess.Popen([exe])
                    return f"✅ Opened {app.title()}"
                except Exception as e:
                    return f"❌ Could not open {app}: {str(e)}"
        
        return "❌ Application not found. Try: notepad, calculator, paint, chrome, edge, explorer, cmd, whatsapp, tiktok, instagram, linkedin"
    
    def _create_file(self, command):
        return "File creation requires specific path. Please provide full path."
    
    def _web_search(self, command, data):
        query = data.get("query", "")
        platform = data.get("platform", "google")
        
        if not query:
            query = command.strip()
        
        if query:
            if platform == "youtube":
                webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
                return f"🎥 Searching YouTube for: {query}"
            elif platform == "tiktok":
                webbrowser.open(f"https://www.tiktok.com/search?q={query}")
                return f"🎵 Searching TikTok for: {query}"
            elif platform == "instagram":
                webbrowser.open(f"https://www.instagram.com/explore/tags/{query}")
                return f"📸 Searching Instagram for: {query}"
            elif platform == "linkedin":
                webbrowser.open(f"https://www.linkedin.com/search/results/all/?keywords={query}")
                return f"💼 Searching LinkedIn for: {query}"
            else:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"🌐 Searching Google for: {query}"
        return "❌ Please specify what to search for"
    
    def _delete_item(self, command):
        return "❌ Delete operation requires confirmation and specific path."
    
    def _type_text(self, command, data):
        text = data.get("text", "")
        if not text:
            text = command.replace("type", "").replace("write", "").strip()
        
        if text:
            time.sleep(2)
            pyautogui.write(text, interval=0.05)
            return f"⌨️  Typed: {text}"
        return "❌ Please specify what to type"
    
    def _click_action(self, command):
        pyautogui.click()
        return "🖱️  Clicked at current position"
    
    def _take_screenshot(self):
        try:
            # Open Windows Snipping Tool
            subprocess.Popen(["SnippingTool.exe"])
            return "📸 Snipping Tool opened. Select area to capture."
        except:
            # Fallback to full screenshot
            screenshot = pyautogui.screenshot()
            path = Path.home() / "Desktop" / f"screenshot_{int(time.time())}.png"
            screenshot.save(path)
            return f"📸 Screenshot saved to {path}"
    
    def _scroll(self, data):
        direction = data.get("direction", "down")
        amount = 3 if direction == "down" else -3
        pyautogui.scroll(amount * 100)
        return f"📜 Scrolled {direction}"
    
    def _press_key(self, data):
        key = data.get("key", "")
        if key:
            pyautogui.press(key)
            return f"⌨️ Pressed: {key}"
        return "❌ Please specify which key to press"
    
    def _open_website(self, data):
        url = data.get("url", "")
        if url:
            if not url.startswith("http"):
                url = "https://" + url
            webbrowser.open(url)
            return f"🌐 Opened: {url}"
        return "❌ Please specify a website URL"
    
    def _send_whatsapp(self, data):
        contact = data.get("contact", "").strip()
        message = data.get("message", "").strip()
        
        if not contact:
            return "❌ Please specify contact name or number\nExample: whatsapp to John message Hello"
        
        if not message:
            return "❌ Please specify message to send\nExample: whatsapp to John message Hello how are you"
        
        try:
            print(f"\n📱 Preparing WhatsApp message...")
            print(f"Contact: {contact}")
            print(f"Message: {message}")
            print("\n⚠️  CLICK on WhatsApp Web tab NOW!")
            print("⏳ Starting in 5 seconds...\n")
            
            time.sleep(5)
            
            # Tab to focus on search box
            print("🔍 Focusing search box...")
            pyautogui.press('tab')
            time.sleep(0.5)
            
            # Type contact name
            print(f"⌨️  Typing contact: {contact}")
            pyautogui.write(contact)
            time.sleep(2)
            
            # Press Tab to move to results, then Enter to select
            print("✅ Selecting contact...")
            pyautogui.press('tab')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(2)
            
            # Type message
            print(f"✍️  Typing message: {message}")
            pyautogui.write(message)
            time.sleep(1)
            
            # Press Enter to send
            print("📤 Sending message...")
            pyautogui.press('enter')
            
            return f"✅ WhatsApp message sent to {contact}: {message}"
        except Exception as e:
            return f"❌ WhatsApp error: {str(e)}\n💡 Make sure WhatsApp Web tab is active and you clicked on it"
    
    def _suggest_commands(self):
        return """❓ Command not recognized. Try:
📱 Social Media:
  • "open whatsapp/tiktok/instagram/linkedin"
  • "whatsapp to John message Hello"
  • "tiktok dance videos"
  • "instagram search travel"
  • "linkedin search jobs"

💻 Apps:
  • "open notepad/calculator/paint/chrome/cmd"

🌐 Web:
  • "search [topic]" - Google search
  • "youtube [topic]" - YouTube search
  • "go to [website]" - Open website

⌨️ Automation:
  • "type [text]" - Type text (2 sec delay)
  • "screenshot" - Take a screenshot
  • "click" - Click at cursor
  • "scroll up/down" - Scroll page
  • "press [key]" - Press a key"""

if __name__ == "__main__":
    agent = ComputerControlAgent()
    print("="*60)
    print("🤖 Computer Control Agent Initialized")
    print("="*60)
    print("\n📋 Available Commands:")
    print("\n📱 Social Media:")
    print("  • open whatsapp/tiktok/instagram/linkedin")
    print("  • whatsapp to [name] message [text]")
    print("  • tiktok [search query]")
    print("  • instagram search [query]")
    print("  • linkedin search [query]")
    print("\n💻 Apps:")
    print("  • open [app] - notepad, calculator, paint, chrome, edge, cmd")
    print("\n🌐 Web:")
    print("  • search [query] - Google search")
    print("  • youtube [query] - YouTube search")
    print("  • go to [website] - Open any website")
    print("\n⌨️ Automation:")
    print("  • type [text] - Type text (2 sec delay)")
    print("  • screenshot - Take a screenshot")
    print("  • click - Click at cursor position")
    print("  • scroll up/down - Scroll page")
    print("  • press [key] - Press keyboard key")
    print("\n  • exit - Quit\n")
    print("⚠️  IMPORTANT: Open WhatsApp Web in your browser FIRST, then keep that tab open!")
    print("💡 TIP: Switch to WhatsApp Web tab within 5 seconds after running a message command\n")
    
    while True:
        try:
            user_input = input("\n💬 Command: ")
            
            if user_input.lower() == "exit":
                print("👋 Goodbye!")
                break
            
            result = agent.execute_command(user_input)
            print(f"\n{result}")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
