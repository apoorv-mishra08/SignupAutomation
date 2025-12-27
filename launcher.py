"""
Launcher for the Newsletter Subscription System with GUI v2
Simple entry point to start the application with direct URL mode
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Launch the GUI application"""
    try:
        import tkinter as tk
        from gui_v2 import AdvancedNewsletterGUIv2
        
        print("\n" + "=" * 60)
        print("Newsletter Subscription Automation System v2.0")
        print("Direct URL Mode - Reliable Form Subscription")
        print("=" * 60)
        print("\nLaunching GUI Application...\n")
        
        root = tk.Tk()
        app = AdvancedNewsletterGUIv2(root)
        root.mainloop()
        
    except ImportError as e:
        print(f"Error: Missing required module: {e}")
        print("\nPlease install all required packages:")
        print("pip install tkinter playwright openai python-dotenv requests")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
