#!/usr/bin/env python3
"""
Advanced Newsletter Subscription Automation GUI - Version 2
Direct URL mode + Meta Ads Library integration for full automation.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import asyncio
import threading
import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from integrated_system import IntegratedNewsletterSystem
from task_tracker import TaskTracker, TaskStatus
from form_filler import SubscriberData, MetaAdsAutomationEngine, FormFiller
from browser_manager import BrowserManager
from form_detector import FormDetector
from config import Config

logger = logging.getLogger("newsletter_scraper")

class AdvancedNewsletterGUIv2:
    """Advanced GUI for newsletter automation with direct URLs and Meta Ads Library"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Newsletter Subscription Automator v2.0 - Meta Ads Edition")
        self.root.geometry("1100x750")
        self.root.resizable(True, True)
        
        # System components
        self.automation_system = None
        self.meta_ads_engine = None
        self.task_tracker = None
        self.output_dir = Path.cwd() / "results"
        self.output_dir.mkdir(exist_ok=True)
        
        # State
        self.is_running = False
        self.urls_queue: List[str] = []
        self.mode = "direct"  # "direct" or "meta_ads"
        
        self._create_widgets()
        
    def _create_widgets(self):
        """Create GUI widgets"""
        # Main notebook (tabbed interface)
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Tab 1: Configuration
        config_frame = ttk.Frame(notebook)
        notebook.add(config_frame, text="⚙️ Configuration")
        self._create_config_tab(config_frame)
        
        # Tab 2: Execution & Progress
        exec_frame = ttk.Frame(notebook)
        notebook.add(exec_frame, text="▶️ Execution & Progress")
        self._create_execution_tab(exec_frame)
        
        # Tab 3: Task Log
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="📋 Task Log")
        self._create_log_tab(log_frame)
        
        # Tab 4: Settings
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="🔧 Settings")
        self._create_settings_tab(settings_frame)
    
    def _create_config_tab(self, parent):
        """Configuration tab with mode selector"""
        # Mode Selector
        mode_frame = ttk.LabelFrame(parent, text="Automation Mode", padding=10)
        mode_frame.pack(fill="x", padx=10, pady=10)
        
        self.mode_var = tk.StringVar(value="direct")
        ttk.Radiobutton(mode_frame, text="📋 Direct URLs (paste newsletter links)", variable=self.mode_var, value="direct", command=self._switch_mode).pack(anchor="w", padx=20, pady=5)
        ttk.Radiobutton(mode_frame, text="🔍 Meta Ads Library (search & auto-signup)", variable=self.mode_var, value="meta_ads", command=self._switch_mode).pack(anchor="w", padx=20, pady=5)
        
        # API Keys Section
        api_frame = ttk.LabelFrame(parent, text="API Configuration", padding=10)
        api_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(api_frame, text="OpenAI API Key:").grid(row=0, column=0, sticky="w")
        self.openai_key_var = tk.StringVar(value=Config.OPENAI_API_KEY or "")
        ttk.Entry(api_frame, textvariable=self.openai_key_var, width=50, show="*").grid(row=0, column=1, sticky="ew", padx=5)
        
        ttk.Label(api_frame, text="OpenAI Model:").grid(row=1, column=0, sticky="w")
        self.model_var = tk.StringVar(value=Config.OPENAI_MODEL or "gpt-4o")
        model_combo = ttk.Combobox(api_frame, textvariable=self.model_var, values=["gpt-4o", "gpt-4", "gpt-3.5-turbo"], width=48)
        model_combo.grid(row=1, column=1, sticky="ew", padx=5)
        
        ttk.Label(api_frame, text="2captcha API Key:").grid(row=2, column=0, sticky="w")
        self.captcha_key_var = tk.StringVar(value=Config.CAPTCHA_API_KEY or "")
        ttk.Entry(api_frame, textvariable=self.captcha_key_var, width=50, show="*").grid(row=2, column=1, sticky="ew", padx=5)
        
        api_frame.columnconfigure(1, weight=1)
        
        # DIRECT MODE: URLs Section
        self.direct_urls_frame = ttk.LabelFrame(parent, text="Target URLs (Direct Mode)", padding=10)
        self.direct_urls_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Label(self.direct_urls_frame, text="Enter URLs (one per line):").pack(anchor="w")
        
        scroll = ttk.Scrollbar(self.direct_urls_frame)
        scroll.pack(side="right", fill="y")
        
        self.urls_text = tk.Text(self.direct_urls_frame, height=8, width=80, yscrollcommand=scroll.set)
        self.urls_text.pack(fill="both", expand=True, pady=5)
        scroll.config(command=self.urls_text.yview)
        
        btn_frame = ttk.Frame(self.direct_urls_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(btn_frame, text="📋 Load Sample URLs", command=self._load_sample_urls).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🗑️ Clear", command=lambda: self.urls_text.delete("1.0", "end")).pack(side="left", padx=5)
        
        # META ADS MODE: Search Section
        self.meta_ads_frame = ttk.LabelFrame(parent, text="Meta Ads Library Search (Meta Ads Mode)", padding=10)
        # Don't pack yet, will be shown in _switch_mode
        
        ttk.Label(self.meta_ads_frame, text="Search Keywords:").grid(row=0, column=0, sticky="w", pady=5)
        self.search_query_var = tk.StringVar(value="Newsletter")
        ttk.Entry(self.meta_ads_frame, textvariable=self.search_query_var, width=40).grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.meta_ads_frame, text="(Try: Newsletter, Subscribe, Email signup, SaaS, etc.)")
        ttk.Label(self.meta_ads_frame, text="(Try: Newsletter, Subscribe, Email signup, SaaS, etc.)").grid(row=1, column=0, columnspan=2, sticky="w", pady=2)
        
        ttk.Label(self.meta_ads_frame, text="Number of Ads to Process:").grid(row=2, column=0, sticky="w", pady=5)
        self.max_ads_var = tk.IntVar(value=10)
        ttk.Spinbox(self.meta_ads_frame, from_=1, to=100, textvariable=self.max_ads_var, width=10).grid(row=2, column=1, sticky="w", padx=5, pady=5)
        
        ttk.Label(self.meta_ads_frame, text="Country Filter:").grid(row=3, column=0, sticky="w", pady=5)
        self.country_filter_var = tk.StringVar(value="ALL")
        country_options = ["ALL", "USA", "UK", "Canada", "UAE", "Australia", "New Zealand", "Tier 1 (All 6)"]
        self.country_combo = ttk.Combobox(self.meta_ads_frame, textvariable=self.country_filter_var, values=country_options, width=38, state="readonly")
        self.country_combo.grid(row=3, column=1, sticky="w", padx=5, pady=5)
        
        self.meta_ads_frame.columnconfigure(1, weight=1)
        
        # Subscriber Data Section
        sub_frame = ttk.LabelFrame(parent, text="Your Subscriber Information", padding=10)
        sub_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(sub_frame, text="Name:").grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar(value="John Doe")
        ttk.Entry(sub_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, sticky="ew", padx=5)
        
        ttk.Label(sub_frame, text="Email:").grid(row=0, column=2, sticky="w")
        self.email_var = tk.StringVar(value="test@example.com")
        ttk.Entry(sub_frame, textvariable=self.email_var, width=30).grid(row=0, column=3, sticky="ew", padx=5)
        
        ttk.Label(sub_frame, text="Phone:").grid(row=1, column=0, sticky="w")
        self.phone_var = tk.StringVar(value="+1-555-0000")
        ttk.Entry(sub_frame, textvariable=self.phone_var, width=30).grid(row=1, column=1, sticky="ew", padx=5)
        
        ttk.Label(sub_frame, text="Company:").grid(row=1, column=2, sticky="w")
        self.company_var = tk.StringVar(value="Acme Corp")
        ttk.Entry(sub_frame, textvariable=self.company_var, width=30).grid(row=1, column=3, sticky="ew", padx=5)
        
        ttk.Label(sub_frame, text="Country/Region:").grid(row=2, column=0, sticky="w")
        self.country_var = tk.StringVar(value="United States")
        ttk.Entry(sub_frame, textvariable=self.country_var, width=30).grid(row=2, column=1, sticky="ew", padx=5)
        
        sub_frame.columnconfigure((1, 3), weight=1)
        
        # Action Buttons
        action_frame = ttk.Frame(parent)
        action_frame.pack(fill="x", padx=10, pady=10)
        
        self.start_btn = ttk.Button(action_frame, text="▶️ START AUTOMATION", command=self._start_automation)
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = ttk.Button(action_frame, text="⏹️ STOP", command=self._stop_automation, state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        self.status_label = ttk.Label(action_frame, text="Status: Ready")
        self.status_label.pack(side="right", padx=5)
    
    def _switch_mode(self):
        """Switch between direct URL and Meta Ads mode"""
        self.mode = self.mode_var.get()
        
        if self.mode == "direct":
            self.meta_ads_frame.pack_forget()
            self.direct_urls_frame.pack(fill="both", expand=True, padx=10, pady=10)
        else:  # meta_ads
            self.direct_urls_frame.pack_forget()
            self.meta_ads_frame.pack(fill="x", padx=10, pady=10)
    
    def _create_execution_tab(self, parent):
        """Execution and progress tab"""
        # Progress bar
        progress_frame = ttk.Frame(parent)
        progress_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(progress_frame, text="Overall Progress:").pack(anchor="w")
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="0%")
        self.progress_label.pack(anchor="w")
        
        # Status counters
        counter_frame = ttk.Frame(parent)
        counter_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(counter_frame, text="Total:", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        self.total_label = ttk.Label(counter_frame, text="0", font=("Arial", 10))
        self.total_label.pack(side="left", padx=5)
        
        ttk.Label(counter_frame, text="Completed:", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        self.completed_label = ttk.Label(counter_frame, text="0", font=("Arial", 10), foreground="green")
        self.completed_label.pack(side="left", padx=5)
        
        ttk.Label(counter_frame, text="Failed:", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        self.failed_label = ttk.Label(counter_frame, text="0", font=("Arial", 10), foreground="red")
        self.failed_label.pack(side="left", padx=5)
        
        ttk.Label(counter_frame, text="In Progress:", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        self.inprogress_label = ttk.Label(counter_frame, text="0", font=("Arial", 10), foreground="orange")
        self.inprogress_label.pack(side="left", padx=5)
        
        # Execution log
        log_frame = ttk.LabelFrame(parent, text="Execution Log", padding=10)
        log_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll = ttk.Scrollbar(log_frame)
        scroll.pack(side="right", fill="y")
        
        self.log_text = tk.Text(log_frame, height=15, width=100, yscrollcommand=scroll.set, state="disabled")
        self.log_text.pack(fill="both", expand=True)
        scroll.config(command=self.log_text.yview)
    
    def _create_log_tab(self, parent):
        """Task log tab"""
        # Treeview for tasks
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_y.pack(side="right", fill="y")
        
        scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")
        
        self.task_tree = ttk.Treeview(
            tree_frame,
            columns=("ID", "Name", "Status", "Start", "Duration", "Result"),
            height=20,
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        self.task_tree.pack(fill="both", expand=True)
        
        scroll_y.config(command=self.task_tree.yview)
        scroll_x.config(command=self.task_tree.xview)
        
        # Configure columns
        self.task_tree.heading("#0", text="Task ID")
        self.task_tree.column("#0", width=100)
        
        for col in ("ID", "Name", "Status", "Start", "Duration", "Result"):
            self.task_tree.heading(col, text=col)
            self.task_tree.column(col, width=120)
        
        # Export button
        export_btn = ttk.Button(parent, text="💾 EXPORT REPORT", command=self._export_report)
        export_btn.pack(side="bottom", padx=10, pady=10)
    
    def _create_settings_tab(self, parent):
        """Settings tab"""
        # Settings options
        settings_frame = ttk.LabelFrame(parent, text="Execution Settings", padding=15)
        settings_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Headless mode
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(settings_frame, text="Run in headless mode (faster, no browser window)", variable=self.headless_var).pack(anchor="w", pady=5)
        
        # Screenshot mode
        self.screenshot_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Capture screenshots for verification", variable=self.screenshot_var).pack(anchor="w", pady=5)
        
        # Export JSON
        self.export_json_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Export results as JSON", variable=self.export_json_var).pack(anchor="w", pady=5)
        
        # Export CSV
        self.export_csv_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Export results as CSV", variable=self.export_csv_var).pack(anchor="w", pady=5)
        
        # Output directory
        output_frame = ttk.Frame(settings_frame)
        output_frame.pack(fill="x", pady=10)
        
        ttk.Label(output_frame, text="Output Directory:").pack(side="left", padx=5)
        self.output_var = tk.StringVar(value=str(self.output_dir))
        ttk.Entry(output_frame, textvariable=self.output_var, width=50).pack(side="left", padx=5, fill="x", expand=True)
        
        browse_btn = ttk.Button(output_frame, text="Browse", command=self._browse_output_dir)
        browse_btn.pack(side="left", padx=5)
        
        # Info section
        info_frame = ttk.LabelFrame(parent, text="ℹ️ Information", padding=10)
        info_frame.pack(fill="x", padx=10, pady=10)
        
        info_text = """
• Enter newsletter URLs directly for reliable testing
• Each URL will be processed sequentially
• AI detects form fields automatically
• CAPTCHAs are solved using 2captcha service
• Progress is tracked in real-time
• Full reports are generated after completion
        """
        ttk.Label(info_frame, text=info_text, justify="left").pack(anchor="w")
    
    def _load_sample_urls(self):
        """Load sample URLs for testing"""
        sample_urls = """https://www.theverge.com/newsletters
https://www.morningbrew.com/daily
https://www.producthunt.com/newsletter
https://www.techcrunch.com/newsletters/
https://www.cnn.com/cnn-newsletters
"""
        self.urls_text.delete("1.0", "end")
        self.urls_text.insert("1.0", sample_urls)
    
    def _browse_output_dir(self):
        """Browse for output directory"""
        dir_path = filedialog.askdirectory(initialdir=self.output_dir)
        if dir_path:
            self.output_var.set(dir_path)
            self.output_dir = Path(dir_path)
    
    def _log(self, message: str, level="INFO"):
        """Add message to log (thread-safe)"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {level}: {message}\n"
        
        def update_log():
            try:
                self.log_text.config(state="normal")
                self.log_text.insert("end", log_message)
                self.log_text.see("end")
                self.log_text.config(state="disabled")
                self.root.update_idletasks()
            except Exception as e:
                logger.error(f"Error logging message: {e}")
        
        # If called from main thread, update directly; otherwise schedule it
        try:
            self.root.after(0, update_log)
        except:
            # Fallback if root is not available
            logger.info(log_message)
    
    def _update_progress(self, current: int, total: int):
        """Update progress bar (thread-safe)"""
        def update():
            if total > 0:
                progress = (current / total) * 100
                self.progress_var.set(progress)
                self.progress_label.config(text=f"{progress:.1f}%")
            self.root.update_idletasks()
        
        try:
            self.root.after(0, update)
        except:
            pass
    
    def _update_counters(self, total: int, completed: int, failed: int, in_progress: int):
        """Update status counters (thread-safe)"""
        def update():
            self.total_label.config(text=str(total))
            self.completed_label.config(text=str(completed))
            self.failed_label.config(text=str(failed))
            self.inprogress_label.config(text=str(in_progress))
            self.root.update_idletasks()
        
        try:
            self.root.after(0, update)
        except:
            pass
    
    def _add_task_to_tree(self, task_id: str, name: str, status: str, start_time: str, duration: str, result: str):
        """Add task to tree view (thread-safe)"""
        def update():
            self.task_tree.insert("", "end", task_id, text=task_id, values=(task_id, name, status, start_time, duration, result))
            self.root.update_idletasks()
        
        try:
            self.root.after(0, update)
        except:
            pass
    
    def _start_automation(self):
        """Start automation in background thread"""
        # Get subscriber data first (needed for both modes)
        try:
            sub_data = SubscriberData(
                name=self.name_var.get(),
                email=self.email_var.get(),
                phone=self.phone_var.get(),
                company=self.company_var.get(),
                country=self.country_var.get()
            )
            self._log(f"Subscriber data: {sub_data.name} ({sub_data.email}, {sub_data.country})", "INFO")
        except Exception as e:
            self._log(f"Error creating subscriber data: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"Invalid subscriber data: {str(e)}")
            return
        
        # Validate based on mode
        if self.mode == "direct":
            urls_text = self.urls_text.get("1.0", "end").strip()
            if not urls_text:
                messagebox.showerror("Error", "Please enter at least one URL")
                return
            self.urls_queue = [url.strip() for url in urls_text.split("\n") if url.strip()]
            self._log(f"Loaded {len(self.urls_queue)} URLs for processing", "INFO")
        else:  # meta_ads
            if not self.search_query_var.get().strip():
                messagebox.showerror("Error", "Please enter search keywords")
                return
            self._log(f"Meta Ads search: '{self.search_query_var.get()}' (max {self.max_ads_var.get()} ads)", "INFO")
        
        self._log("=" * 60, "INFO")
        self._log("STARTING AUTOMATION SESSION", "INFO")
        self._log("=" * 60, "INFO")
        
        # Update UI
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_label.config(text="Status: Running...", foreground="orange")
        self.is_running = True
        
        self._log("Starting background automation thread", "INFO")
        
        # Run automation in thread
        thread = threading.Thread(
            target=self._run_automation, 
            args=(sub_data,), 
            daemon=True,
            name="AutomationThread"
        )
        thread.start()
        self._log("Background thread started successfully", "INFO")
    
    def _run_automation(self, sub_data: SubscriberData):
        """Run automation in thread"""
        try:
            self._log("Initializing asyncio event loop", "INFO")
            asyncio.run(self._async_automation(sub_data))
        except Exception as e:
            error_msg = f"Automation error: {str(e)}"
            self._log(error_msg, "ERROR")
            logger.exception(error_msg)
            try:
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            except:
                pass
        finally:
            self.is_running = False
            def reset_ui():
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")
                self.status_label.config(text="Status: Ready", foreground="black")
            try:
                self.root.after(0, reset_ui)
            except:
                pass
            self._log("Automation thread completed", "INFO")
    
    async def _async_automation(self, sub_data: SubscriberData):
        """Async automation workflow"""
        self._log("=" * 60, "INFO")
        self._log("STARTING AUTOMATION SESSION", "INFO")
        self._log("=" * 60, "INFO")
        
        # Initialize task tracker with unique session ID
        session_id = str(uuid.uuid4())[:8]
        self._log(f"Session ID: {session_id}", "INFO")
        
        # Update config with GUI values
        Config.OPENAI_API_KEY = self.openai_key_var.get()
        Config.OPENAI_MODEL = self.model_var.get()
        Config.CAPTCHA_API_KEY = self.captcha_key_var.get()
        
        self._log(f"Configuration loaded (Model: {Config.OPENAI_MODEL})", "INFO")
        
        self.task_tracker = TaskTracker(session_id=session_id)
        
        # Run appropriate automation mode
        if self.mode == "direct":
            await self._async_direct_mode(sub_data)
        else:  # meta_ads
            await self._async_meta_ads_mode(sub_data)
    
    async def _async_direct_mode(self, sub_data: SubscriberData):
        """Direct URL mode automation"""
        self.automation_system = IntegratedNewsletterSystem()
        
        task_init = self.task_tracker.add_task(
            "task_init",
            "System Initialization",
            "Initializing browser and API connections"
        )
        
        try:
            await self.automation_system.initialize()
            self.task_tracker.update_task(task_init, TaskStatus.COMPLETED, "System ready")
            self._log("[SUCCESS] System initialized successfully")
        except Exception as e:
            self.task_tracker.update_task(task_init, TaskStatus.FAILED, "", str(e))
            self._log(f"[FAILED] System initialization failed: {e}", "ERROR")
            return
        
        # Process each URL
        total_urls = len(self.urls_queue)
        completed = 0
        failed = 0
        
        for idx, url in enumerate(self.urls_queue, 1):
            if not self.is_running:
                self._log("Automation stopped by user")
                break
            
            self._update_progress(idx - 1, total_urls)
            self._update_counters(total_urls, completed, failed, 1)
            
            self._log(f"\nProcessing URL {idx}/{total_urls}: {url}")
            
            task_id = f"task_url_{idx}"
            task = self.task_tracker.add_task(
                task_id,
                f"Newsletter Subscription {idx}",
                f"Processing {url}"
            )
            
            try:
                self.task_tracker.update_task(task, TaskStatus.IN_PROGRESS, "Processing...")
                
                result = await self.automation_system.subscribe_single(
                    url=url,
                    subscriber=sub_data
                )
                
                if result.success:
                    self.task_tracker.update_task(task, TaskStatus.COMPLETED, "Subscription successful")
                    self._log(f"[SUCCESS] Newsletter subscription completed", "INFO")
                    completed += 1
                    status_str = "Completed"
                else:
                    error_msg = result.error or "Unknown error"
                    self.task_tracker.update_task(task, TaskStatus.FAILED, "", error_msg)
                    self._log(f"[FAILED] {error_msg}", "WARNING")
                    failed += 1
                    status_str = "Failed"
                
                self._add_task_to_tree(task_id, f"Newsletter {idx}", status_str, datetime.now().strftime("%H:%M:%S"), "N/A", result.error or "Success")
                
            except Exception as e:
                error_str = str(e)
                self.task_tracker.update_task(task, TaskStatus.FAILED, "", error_str)
                self._log(f"[FAILED] ERROR: {error_str}", "ERROR")
                failed += 1
                self._add_task_to_tree(task_id, f"Newsletter {idx}", "Failed", datetime.now().strftime("%H:%M:%S"), "N/A", error_str)
        
        self._update_progress(total_urls, total_urls)
        self._update_counters(total_urls, completed, failed, 0)
        
        # Final summary
        self._log("\n" + "=" * 60)
        self._log(f"AUTOMATION COMPLETE - {completed}/{total_urls} successful")
        self._log("=" * 60)
        
        if self.automation_system and self.automation_system.browser:
            await self.automation_system.browser.close()
        
        # Auto-export if enabled
        if self.export_json_var.get() or self.export_csv_var.get():
            self._export_report()
    
    async def _async_meta_ads_mode(self, sub_data: SubscriberData):
        """Meta Ads Library mode automation"""
        task_init = self.task_tracker.add_task(
            "task_init",
            "System Initialization",
            "Initializing browser and Meta Ads components"
        )
        
        try:
            # Initialize components
            self._log("Initializing Meta Ads automation engine...", "INFO")
            
            browser = BrowserManager(headless=Config.HEADLESS)
            form_detector = FormDetector()
            
            await browser.initialize()
            form_filler = FormFiller(browser, form_detector)
            self.meta_ads_engine = MetaAdsAutomationEngine(
                browser=browser,
                form_detector=form_detector,
                form_filler=form_filler
            )
            
            self.task_tracker.update_task(task_init, TaskStatus.COMPLETED, "Meta Ads engine ready")
            self._log("[SUCCESS] Meta Ads engine initialized successfully")
        except Exception as e:
            self.task_tracker.update_task(task_init, TaskStatus.FAILED, "", str(e))
            self._log(f"[FAILED] System initialization failed: {e}", "ERROR")
            return
        
        # Run Meta Ads automation
        try:
            search_query = self.search_query_var.get()
            max_ads = self.max_ads_var.get()
            
            # Map country display names to codes
            country_display = self.country_filter_var.get()
            country_map = {
                "ALL": "ALL",
                "USA": "US",
                "UK": "GB",
                "Canada": "CA",
                "UAE": "AE",
                "Australia": "AU",
                "New Zealand": "NZ",
                "Tier 1 (All 6)": "US,GB,CA,AE,AU,NZ"
            }
            country = country_map.get(country_display, country_display)
            
            self._log(f"\n[META ADS] Starting search: '{search_query}'", "INFO")
            self._log(f"[META ADS] Max ads: {max_ads}, Country: {country_display} ({country})", "INFO")
            
            result = await self.meta_ads_engine.run_full_automation(
                search_query=search_query,
                subscriber_data=sub_data,
                country=country,
                max_ads=max_ads,
                take_screenshots=self.screenshot_var.get()
            )
            
            # Update UI with results
            self._update_progress(100, 100)
            self._update_counters(
                result.urls_extracted,
                result.subscriptions_successful,
                result.subscriptions_failed,
                0
            )
            
            # Log all results
            self._log(f"\n" + "=" * 60, "INFO")
            self._log(f"URLs EXTRACTED:        {result.urls_extracted}", "INFO")
            self._log(f"Subscriptions Attempted: {result.subscriptions_attempted}", "INFO")
            self._log(f"Subscriptions Successful: {result.subscriptions_successful}", "INFO")
            self._log(f"Subscriptions Failed:    {result.subscriptions_failed}", "INFO")
            
            if result.subscriptions_attempted > 0:
                success_rate = (result.subscriptions_successful / result.subscriptions_attempted) * 100
                self._log(f"Success Rate:          {success_rate:.1f}%", "INFO")
            
            self._log("=" * 60, "INFO")
            
            # Add to task tree
            for idx, res in enumerate(result.results, 1):
                status = "Completed" if res.get('success') else "Failed"
                error = res.get('error', 'Success')
                self._add_task_to_tree(
                    f"meta_ads_{idx}",
                    f"Meta Ads {idx}: {res.get('url', 'N/A')[:50]}",
                    status,
                    datetime.now().strftime("%H:%M:%S"),
                    "N/A",
                    error
                )
            
            self._log(f"[SUCCESS] Meta Ads automation completed", "INFO")
            
            # Export results
            if self.export_json_var.get():
                json_file = self.output_dir / f"meta_ads_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(json_file, 'w') as f:
                    json.dump({
                        'session_id': self.task_tracker.session_id,
                        'search_query': search_query,
                        'urls_extracted': result.urls_extracted,
                        'subscriptions_successful': result.subscriptions_successful,
                        'subscriptions_failed': result.subscriptions_failed,
                        'results': result.results
                    }, f, indent=2)
                self._log(f"[SUCCESS] Results exported to {json_file}", "INFO")
            
        except Exception as e:
            error_str = str(e)
            self.task_tracker.update_task(task_init, TaskStatus.FAILED, "", error_str)
            self._log(f"[FAILED] Meta Ads automation error: {error_str}", "ERROR")
            logger.exception(error_str)
        finally:
            if 'browser' in locals() and browser:
                await browser.close()
        
        # Auto-export if enabled
        if self.export_json_var.get() or self.export_csv_var.get():
            self._export_report()
    
    def _stop_automation(self):
        """Stop automation"""
        self.is_running = False
        self._log("Stopping automation...")
    
    def _export_report(self):
        """Export task report"""
        if not self.task_tracker:
            messagebox.showwarning("Warning", "No tasks to export")
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if self.export_json_var.get():
                json_path = self.output_dir / f"task_report_{timestamp}.json"
                self.task_tracker.save_report(str(json_path), format="json")
                self._log(f"[SUCCESS] JSON report saved: {json_path}")
            
            if self.export_csv_var.get():
                csv_path = self.output_dir / f"task_report_{timestamp}.csv"
                self.task_tracker.save_report(str(csv_path), format="csv")
                self._log(f"[SUCCESS] CSV report saved: {csv_path}")
            
            messagebox.showinfo("Success", f"Reports exported to {self.output_dir}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")


def main():
    """Main entry point"""
    root = tk.Tk()
    app = AdvancedNewsletterGUIv2(root)
    root.mainloop()


if __name__ == "__main__":
    main()
