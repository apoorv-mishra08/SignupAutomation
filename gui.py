"""
Advanced GUI for Newsletter Subscription System with Meta Ads Scraping
Complete integrated interface with task tracking and progress reporting
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import asyncio
import threading
import os
import json
from datetime import datetime
from uuid import uuid4
from dotenv import load_dotenv, set_key

from integrated_system import IntegratedNewsletterSystem
from form_filler import SubscriberData, MetaAdsAutomationEngine, FormFiller
from form_detector import FormDetector
from meta_scraper import MetaAdsScraper
from browser_manager import BrowserManager
from task_tracker import TaskTracker, TaskStatus
from config import Config

class AdvancedNewsletterGUI:
    """Advanced GUI with task tracking and reporting"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Meta Ads Newsletter Automator - Enterprise Edition")
        self.root.geometry("1200x800")
        self.root.configure(padx=20, pady=20)
        
        # State variables
        self.loop = None
        self.system = None
        self.is_running = False
        self.session_id = str(uuid4())[:8]
        self.task_tracker = TaskTracker(self.session_id)
        
        self._setup_styles()
        self._create_widgets()
        self._load_settings()
        
        self.log(f"Session initialized: {self.session_id}")
        
    def _setup_styles(self):
        """Configure UI styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"), foreground="#1f77b4")
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=10)
        style.configure("Success.TLabel", font=("Segoe UI", 10), foreground="#2ca02c")
        style.configure("Error.TLabel", font=("Segoe UI", 10), foreground="#d62728")
        
    def _create_widgets(self):
        """Create all GUI widgets"""
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Tab 1: Configuration
        self._create_config_tab()
        
        # Tab 2: Execution & Progress
        self._create_execution_tab()
        
        # Tab 3: Task Log
        self._create_log_tab()
        
        # Tab 4: Settings
        self._create_settings_tab()
        
        # Bottom control buttons
        self._create_bottom_controls()
        
    def _create_config_tab(self):
        """Create configuration tab"""
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="Configuration")
        
        # Create scrollable frame
        scroll = ttk.Scrollbar(config_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        canvas = tk.Canvas(config_frame, yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.config(command=canvas.yview)
        
        main_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=main_frame, anchor=tk.NW)
        
        # --- API Configuration ---
        api_frame = ttk.LabelFrame(main_frame, text=" API Keys & Configuration ", padding=15)
        api_frame.pack(fill=tk.X, padx=10, pady=10)
        
        fields = [
            ("OpenAI API Key:", "openai_key", "*"),
            ("OpenAI Model:", "openai_model", ""),
            ("2Captcha API Key:", "captcha_key", "*"),
            ("Meta Ads Search Query:", "search_query", ""),
            ("Max Ads to Process:", "max_ads", ""),
        ]
        
        self.config_vars = {}
        for i, (label, var_name, show_char) in enumerate(fields):
            ttk.Label(api_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            var = tk.StringVar()
            self.config_vars[var_name] = var
            
            if "Max" in label:
                ttk.Spinbox(api_frame, from_=1, to=100, textvariable=var).grid(row=i, column=1, sticky=tk.EW, pady=5)
            else:
                entry = ttk.Entry(api_frame, textvariable=var)
                if show_char:
                    entry.config(show=show_char)
                entry.grid(row=i, column=1, sticky=tk.EW, pady=5)
        
        api_frame.columnconfigure(1, weight=1)
        
        # --- Subscriber Information ---
        sub_frame = ttk.LabelFrame(main_frame, text=" Subscriber Details ", padding=15)
        sub_frame.pack(fill=tk.X, padx=10, pady=10)
        
        sub_fields = [
            ("Full Name:", "sub_name"),
            ("Email Address:", "sub_email"),
            ("Phone Number:", "sub_phone"),
            ("Company Name:", "sub_company"),
        ]
        
        self.sub_vars = {}
        for i, (label, var_name) in enumerate(sub_fields):
            ttk.Label(sub_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            var = tk.StringVar()
            self.sub_vars[var_name] = var
            ttk.Entry(sub_frame, textvariable=var).grid(row=i, column=1, sticky=tk.EW, pady=5)
        
        sub_frame.columnconfigure(1, weight=1)
        
        # Update canvas scroll region
        main_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
    def _create_execution_tab(self):
        """Create execution and progress tab"""
        exec_frame = ttk.Frame(self.notebook)
        self.notebook.add(exec_frame, text="Execution & Progress")
        
        # Progress section
        progress_frame = ttk.LabelFrame(exec_frame, text=" Task Progress ", padding=15)
        progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        
        # Status grid
        status_grid = ttk.Frame(progress_frame)
        status_grid.pack(fill=tk.X)
        
        statuses = [
            ("Total Tasks:", "total_tasks", "0"),
            ("Completed:", "completed_tasks", "0"),
            ("Failed:", "failed_tasks", "0"),
            ("In Progress:", "progress_tasks", "0"),
        ]
        
        self.status_labels = {}
        for i, (label, var_name, default) in enumerate(statuses):
            row = i // 2
            col = i % 2
            
            ttk.Label(status_grid, text=label, style="Header.TLabel").grid(row=row, column=col*2, sticky=tk.W, padx=5, pady=5)
            label_widget = ttk.Label(status_grid, text=default, style="Header.TLabel")
            label_widget.grid(row=row, column=col*2+1, sticky=tk.W, padx=5, pady=5)
            self.status_labels[var_name] = label_widget
        
        # Current status
        self.current_status_var = tk.StringVar(value="Ready to start...")
        ttk.Label(exec_frame, textvariable=self.current_status_var, style="Header.TLabel").pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Real-time log
        log_frame = ttk.LabelFrame(exec_frame, text=" Execution Log ", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.exec_log_area = scrolledtext.ScrolledText(log_frame, height=20, font=("Consolas", 9))
        self.exec_log_area.pack(fill=tk.BOTH, expand=True)
        
    def _create_log_tab(self):
        """Create detailed task log tab"""
        log_frame = ttk.Frame(self.notebook)
        self.notebook.add(log_frame, text="Task Log")
        
        # Tree view for tasks
        tree_frame = ttk.LabelFrame(log_frame, text=" Task History ", padding=10)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("ID", "Name", "Status", "Start Time", "Duration", "Result")
        self.task_tree = ttk.Treeview(tree_frame, columns=columns, height=15)
        
        # Define column headings
        self.task_tree.column("#0", width=0, stretch=tk.NO)
        for col in columns:
            self.task_tree.column(col, anchor=tk.W, width=150)
            self.task_tree.heading(col, text=col, anchor=tk.W)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.task_tree.yview)
        self.task_tree.configure(yscroll=scrollbar.set)
        
        self.task_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def _create_settings_tab(self):
        """Create settings tab"""
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="Settings")
        
        # Execution settings
        exec_settings = ttk.LabelFrame(settings_frame, text=" Execution Settings ", padding=15)
        exec_settings.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(exec_settings, text="Headless Mode:").grid(row=0, column=0, sticky=tk.W)
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(exec_settings, variable=self.headless_var).grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(exec_settings, text="Export Results:").grid(row=1, column=0, sticky=tk.W)
        self.export_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(exec_settings, variable=self.export_var).grid(row=1, column=1, sticky=tk.W)
        
        ttk.Label(exec_settings, text="Save Screenshots:").grid(row=2, column=0, sticky=tk.W)
        self.screenshots_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(exec_settings, variable=self.screenshots_var).grid(row=2, column=1, sticky=tk.W)
        
        # Output directory
        output_frame = ttk.LabelFrame(settings_frame, text=" Output Directory ", padding=15)
        output_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(output_frame, text="Directory:").pack(anchor=tk.W)
        dir_frame = ttk.Frame(output_frame)
        dir_frame.pack(fill=tk.X, pady=5)
        
        self.output_dir_var = tk.StringVar(value=os.getcwd())
        ttk.Entry(output_frame, textvariable=self.output_dir_var).pack(fill=tk.X)
        
        ttk.Button(output_frame, text="Browse", command=self._browse_directory).pack(anchor=tk.W, pady=5)
        
    def _create_bottom_controls(self):
        """Create bottom control buttons"""
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.start_btn = ttk.Button(control_frame, text="START AUTOMATION", style="Action.TButton", command=self.start_automation)
        self.start_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.stop_btn = ttk.Button(control_frame, text="STOP", state=tk.DISABLED, command=self.stop_automation)
        self.stop_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        
        self.export_btn = ttk.Button(control_frame, text="EXPORT REPORT", command=self.export_report)
        self.export_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
    def _load_settings(self):
        """Load saved settings from .env"""
        load_dotenv()
        
        self.config_vars["openai_key"].set(os.getenv("OPENAI_API_KEY", ""))
        self.config_vars["openai_model"].set(os.getenv("OPENAI_MODEL", "gpt-4o"))
        self.config_vars["captcha_key"].set(os.getenv("CAPTCHA_API_KEY", ""))
        self.config_vars["search_query"].set(os.getenv("SEARCH_QUERY", "SaaS Marketing"))
        self.config_vars["max_ads"].set(os.getenv("MAX_ADS", "5"))
        
        self.sub_vars["sub_name"].set(os.getenv("SUB_NAME", "John Doe"))
        self.sub_vars["sub_email"].set(os.getenv("SUB_EMAIL", "test@example.com"))
        self.sub_vars["sub_phone"].set(os.getenv("SUB_PHONE", "+1234567890"))
        self.sub_vars["sub_company"].set(os.getenv("SUB_COMPANY", "Acme Corp"))
        
    def _browse_directory(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
            
    def log(self, message: str, level: str = "INFO"):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.exec_log_area.insert(tk.END, f"[{timestamp}] {level}: {message}\n")
        self.exec_log_area.see(tk.END)
        self.root.update_idletasks()
        
    def update_progress(self, current: float, total: float):
        """Update progress bar"""
        if total > 0:
            progress = (current / total) * 100
            self.progress_var.set(progress)
        self.root.update_idletasks()
        
    def update_status(self, status_dict: dict):
        """Update status labels"""
        self.status_labels["total_tasks"].config(text=str(status_dict.get("total_tasks", 0)))
        self.status_labels["completed_tasks"].config(text=str(status_dict.get("completed", 0)))
        self.status_labels["failed_tasks"].config(text=str(status_dict.get("failed", 0)))
        self.status_labels["progress_tasks"].config(text=str(status_dict.get("in_progress", 0)))
        
    def add_task_to_tree(self, task_id: str, name: str, status: str, start_time: str, duration: str = "-", result: str = "-"):
        """Add task to tree view"""
        self.task_tree.insert("", tk.END, values=(task_id, name, status, start_time, duration, result))
        
    def _validate_config(self) -> bool:
        """Validate configuration"""
        if not self.config_vars["openai_key"].get():
            messagebox.showerror("Error", "OpenAI API Key is required")
            return False
        if not self.sub_vars["sub_email"].get():
            messagebox.showerror("Error", "Email is required")
            return False
        return True
        
    def start_automation(self):
        """Start the automation process"""
        if not self._validate_config():
            return
            
        # Save settings
        env_path = os.path.join(os.getcwd(), ".env")
        set_key(env_path, "OPENAI_API_KEY", self.config_vars["openai_key"].get())
        set_key(env_path, "OPENAI_MODEL", self.config_vars["openai_model"].get())
        set_key(env_path, "CAPTCHA_API_KEY", self.config_vars["captcha_key"].get())
        
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.exec_log_area.delete(1.0, tk.END)
        
        # Run in separate thread
        threading.Thread(target=self._run_automation, daemon=True).start()
        
    def stop_automation(self):
        """Stop the automation"""
        self.is_running = False
        self.log("Stopping automation...", "WARNING")
        self.stop_btn.config(state=tk.DISABLED)
        
    def _run_automation(self):
        """Run automation in a separate thread"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._execute_automation())
        
    async def _execute_automation(self):
        """Execute the full automation process with Meta Ads integration"""
        try:
            self.log("=" * 80)
            self.log("META ADS AUTOMATION SESSION STARTED", "INFO")
            self.log("=" * 80)
            
            # Task 1: Initialize System
            init_task = self.task_tracker.add_task("task_init", "System Initialization", "Initializing browser and API connections")
            self.current_status_var.set("Initializing system...")
            self.add_task_to_tree("task_init", "System Initialization", "IN_PROGRESS", datetime.now().strftime("%H:%M:%S"))
            
            # Initialize browser
            self.log("Initializing browser...", "INFO")
            browser = BrowserManager(headless=self.headless_var.get(), timeout=60000)  # 60 seconds timeout
            await browser.initialize()
            
            # Initialize form detection and filling
            form_detector = FormDetector(
                api_key=self.config_vars["openai_key"].get(),
                model=self.config_vars["openai_model"].get()
            )
            form_filler = FormFiller(browser, form_detector)
            
            # Initialize Meta Ads automation engine
            automation_engine = MetaAdsAutomationEngine(browser, form_detector, form_filler)
            
            self.task_tracker.update_task("task_init", TaskStatus.COMPLETED, result="System initialized")
            self.log("✓ System initialized successfully", "SUCCESS")
            
            # Prepare subscriber data
            subscriber = SubscriberData(
                name=self.sub_vars["sub_name"].get(),
                email=self.sub_vars["sub_email"].get(),
                phone=self.sub_vars["sub_phone"].get(),
                company=self.sub_vars["sub_company"].get()
            )
            
            self.log(f"Using subscriber: {subscriber.email}", "INFO")
            
            # Task 2: Run Meta Ads Automation
            search_query = self.config_vars["search_query"].get()
            max_ads = int(self.config_vars["max_ads"].get())
            
            automation_task = self.task_tracker.add_task("task_automation", "Meta Ads Automation", "Searching ads and processing subscriptions")
            self.add_task_to_tree("task_automation", "Meta Ads Automation", "IN_PROGRESS", datetime.now().strftime("%H:%M:%S"))
            
            self.log(f"Starting automation for: '{search_query}'", "INFO")
            self.log(f"Configuration: Max Ads={max_ads}", "INFO")
            
            # Define progress callback
            def progress_callback(message: str, progress: float):
                self.log(message, "INFO")
                self.update_progress(progress, 100)
                self.current_status_var.set(message)
            
            # Run full automation
            automation_result = await automation_engine.run_with_callback(
                search_query=search_query,
                subscriber_data=subscriber,
                country="ALL",
                max_ads=max_ads,
                take_screenshots=self.screenshots_var.get(),
                progress_callback=progress_callback
            )
            
            # Update task with results
            self.task_tracker.update_task("task_automation", TaskStatus.COMPLETED, 
                                         result=f"{automation_result.subscriptions_successful}/{automation_result.subscriptions_attempted} successful",
                                         details={
                                             "urls_extracted": automation_result.urls_extracted,
                                             "subscriptions_attempted": automation_result.subscriptions_attempted,
                                             "subscriptions_successful": automation_result.subscriptions_successful,
                                             "subscriptions_failed": automation_result.subscriptions_failed
                                         })
            
            # Task 3: Export Results
            export_task = self.task_tracker.add_task("task_export", "Export Results", "Exporting automation results")
            self.add_task_to_tree("task_export", "Export Results", "IN_PROGRESS", datetime.now().strftime("%H:%M:%S"))
            
            if self.export_var.get():
                output_dir = self.output_dir_var.get()
                os.makedirs(output_dir, exist_ok=True)
                
                # Export JSON results
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                result_file = os.path.join(output_dir, f"automation_results_{timestamp}.json")
                automation_engine.export_results(result_file)
                self.log(f"✓ Results exported to: {result_file}", "SUCCESS")
                
                # Create summary report
                summary = {
                    "session_id": self.session_id,
                    "timestamp": datetime.now().isoformat(),
                    "search_query": search_query,
                    "subscriber_email": subscriber.email,
                    "urls_extracted": automation_result.urls_extracted,
                    "subscriptions_attempted": automation_result.subscriptions_attempted,
                    "subscriptions_successful": automation_result.subscriptions_successful,
                    "subscriptions_failed": automation_result.subscriptions_failed,
                    "success_rate": (automation_result.subscriptions_successful / max(automation_result.subscriptions_attempted, 1)) * 100,
                    "detailed_results": automation_result.results
                }
                
                summary_file = os.path.join(output_dir, f"automation_summary_{timestamp}.json")
                with open(summary_file, 'w') as f:
                    json.dump(summary, f, indent=2)
                
                self.log(f"✓ Summary exported to: {summary_file}", "SUCCESS")
            
            self.task_tracker.update_task("task_export", TaskStatus.COMPLETED, result="Results exported")
            
            # Update overall status
            summary = self.task_tracker.get_summary()
            self.update_status(summary)
            
            # Final report
            self.log("=" * 80)
            self.log("META ADS AUTOMATION SESSION COMPLETED", "SUCCESS")
            self.log("=" * 80)
            self.log(f"URLs Extracted:              {automation_result.urls_extracted}", "INFO")
            self.log(f"Subscriptions Attempted:     {automation_result.subscriptions_attempted}", "INFO")
            self.log(f"Subscriptions Successful:    {automation_result.subscriptions_successful}", "INFO")
            self.log(f"Subscriptions Failed:        {automation_result.subscriptions_failed}", "INFO")
            
            if automation_result.subscriptions_attempted > 0:
                success_rate = (automation_result.subscriptions_successful / automation_result.subscriptions_attempted) * 100
                self.log(f"Success Rate:                {success_rate:.1f}%", "SUCCESS")
            
            self.log("=" * 80)
            
            self.current_status_var.set("Automation completed successfully!")
            self.update_progress(100, 100)
            messagebox.showinfo("Success", f"Automation completed!\n\n"
                                          f"Successful: {automation_result.subscriptions_successful}\n"
                                          f"Failed: {automation_result.subscriptions_failed}")
            
        except Exception as e:
            self.log(f"CRITICAL ERROR: {str(e)}", "ERROR")
            self.current_status_var.set("Error occurred - check logs")
            messagebox.showerror("Error", f"Automation failed: {str(e)}")
        finally:
            if 'browser' in locals():
                try:
                    await browser.close()
                    self.log("Browser closed", "INFO")
                except:
                    pass
            
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.is_running = False
            
    def export_report(self):
        """Export task report"""
        try:
            output_dir = self.output_dir_var.get()
            json_file, csv_file = self.task_tracker.save_report(output_dir)
            
            # Also export subscription results if available
            if self.system and self.system.results:
                import csv as csv_module
                csv_results = os.path.join(output_dir, f"subscriptions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
                with open(csv_results, 'w', newline='', encoding='utf-8') as f:
                    writer = csv_module.writer(f)
                    writer.writerow(["URL", "Success", "Email", "Fields Detected", "CAPTCHA Solved", "Error", "Timestamp"])
                    for r in self.system.results:
                        writer.writerow([r.url, r.success, r.email_used, r.form_fields_detected, r.captcha_solved, r.error, r.timestamp])
                
                self.log(f"Subscription results exported to: {csv_results}", "SUCCESS")
            
            self.log(f"Task report exported to: {json_file}", "SUCCESS")
            messagebox.showinfo("Success", f"Reports exported successfully!\n\nJSON: {json_file}\nCSV: {csv_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedNewsletterGUI(root)
    root.mainloop()
