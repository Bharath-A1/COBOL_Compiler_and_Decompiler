"""
Enhanced Cool COBOL Compiler GUI - Improved UX
Better layout with cool colors but compact design for better usability
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import time
from pathlib import Path
from typing import Optional, Dict, Any
import random
import string
import webbrowser
import subprocess

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.compiler import COBOLCompiler, CompilationError
from src.decompiler import COBOLDecompiler, DecompilationError
from src.security import SecurityManager
from src.load_module import LoadModuleFormat


class EnhancedCoolGUI:
    """Enhanced Cool GUI with better UX"""
    
    def __init__(self):
        self.root = tk.Tk()
        
        # Initialize backend components
        self.compiler = COBOLCompiler()
        self.decompiler = COBOLDecompiler()
        self.security_manager = SecurityManager()
        
        # Setup GUI
        self.setup_cool_styling()
        self.create_widgets()
        
    def setup_cool_styling(self):
        """Configure cool modern styling with better UX"""
        self.root.title("🚀 COBOL Compiler Studio - Enhanced Cool Edition")
        self.root.geometry("1200x800")
        self.root.minsize(1100, 750)
        
        # Cool color palette - optimized for better readability
        self.colors = {
            'bg_dark': '#1a1d29',          # Main background
            'bg_medium': '#252838',        # Card background
            'bg_light': '#2d3748',         # Input background
            'accent_cyan': '#22d3ee',      # Primary accent - brighter
            'accent_green': '#34d399',     # Success - brighter
            'accent_purple': '#a78bfa',    # Accent - brighter
            'accent_orange': '#fb923c',    # Warning - brighter
            'accent_red': '#f87171',       # Error - brighter
            'text_white': '#ffffff',       # Pure white text
            'text_gray': '#d1d5db',        # Light gray text
            'text_dark': '#9ca3af'         # Darker gray text
        }
        
        # Set main background
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Configure ttk styles with better contrast
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Enhanced notebook styling
        self.style.configure('Enhanced.TNotebook', 
                           background=self.colors['bg_dark'],
                           borderwidth=0)
        
        self.style.configure('Enhanced.TNotebook.Tab',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['text_gray'],
                           padding=[15, 8],
                           borderwidth=1,
                           focuscolor='none',
                           font=('Segoe UI', 10, 'bold'))
        
        self.style.map('Enhanced.TNotebook.Tab',
                      background=[('selected', self.colors['accent_cyan']),
                                ('active', self.colors['accent_purple'])],
                      foreground=[('selected', self.colors['bg_dark']),
                                ('active', self.colors['text_white'])])
        
        # Enhanced button styles
        self.style.configure('EnhancedPrimary.TButton',
                           background=self.colors['accent_cyan'],
                           foreground=self.colors['bg_dark'],
                           borderwidth=0,
                           focuscolor='none',
                           padding=[20, 8],
                           font=('Segoe UI', 10, 'bold'))
        
        self.style.map('EnhancedPrimary.TButton',
                      background=[('active', '#0891b2'),
                                ('pressed', '#0e7490')])
        
        self.style.configure('EnhancedSuccess.TButton',
                           background=self.colors['accent_green'],
                           foreground=self.colors['bg_dark'],
                           borderwidth=0,
                           focuscolor='none',
                           padding=[12, 6],
                           font=('Segoe UI', 9, 'bold'))
        
        self.style.configure('EnhancedWarning.TButton',
                           background=self.colors['accent_orange'],
                           foreground=self.colors['bg_dark'],
                           borderwidth=0,
                           focuscolor='none',
                           padding=[12, 6],
                           font=('Segoe UI', 9, 'bold'))
        
        # Enhanced frame styles
        self.style.configure('EnhancedCard.TFrame',
                           background=self.colors['bg_medium'],
                           borderwidth=1,
                           relief='solid')
        
        self.style.configure('EnhancedMain.TFrame',
                           background=self.colors['bg_dark'])
        
        # Enhanced label styles
        self.style.configure('EnhancedTitle.TLabel',
                           background=self.colors['bg_dark'],
                           foreground=self.colors['accent_cyan'],
                           font=('Segoe UI', 16, 'bold'))
        
        self.style.configure('EnhancedHeader.TLabel',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['text_white'],
                           font=('Segoe UI', 11, 'bold'))
        
        self.style.configure('EnhancedLabel.TLabel',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['text_gray'],
                           font=('Segoe UI', 9))
        
        # Enhanced entry styles
        self.style.configure('Enhanced.TEntry',
                           fieldbackground=self.colors['bg_light'],
                           foreground=self.colors['text_white'],
                           borderwidth=1,
                           insertcolor=self.colors['accent_cyan'],
                           relief='solid',
                           padding=[8, 5])
        
        # Enhanced labelframe styles
        self.style.configure('Enhanced.TLabelframe',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['accent_cyan'],
                           borderwidth=1,
                           relief='solid')
        
        self.style.configure('Enhanced.TLabelframe.Label',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['accent_cyan'],
                           font=('Segoe UI', 10, 'bold'))
        
        # Enhanced checkbutton styles
        self.style.configure('Enhanced.TCheckbutton',
                           background=self.colors['bg_medium'],
                           foreground=self.colors['text_gray'],
                           focuscolor='none',
                           font=('Segoe UI', 9))
        
        # Center window
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
    def create_widgets(self):
        """Create all widgets with enhanced layout"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="15", style='EnhancedMain.TFrame')
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Enhanced header - more compact
        self.create_enhanced_header(main_frame)
        
        # Enhanced notebook with better sizing
        self.notebook = ttk.Notebook(main_frame, style='Enhanced.TNotebook')
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(15, 10))
        
        # Create enhanced tabs with compact layouts
        self.create_enhanced_compile_tab()
        self.create_enhanced_decompile_tab()
        self.create_enhanced_verify_tab()
        self.create_enhanced_info_tab()
        
        # Enhanced status bar
        self.create_enhanced_status_bar(main_frame)
        
        # Enhanced log area - more compact
        self.create_enhanced_log_area(main_frame)
        
        # Initialize after everything is created
        self.log_message("🚀 Enhanced Cool Edition loaded successfully!", "success")
        self.log_message("💡 Better UX with compact layout - all features visible!", "info")
        self.refresh_system_info()
        
    def create_enhanced_header(self, parent):
        """Create compact enhanced header"""
        header_frame = ttk.Frame(parent, style='EnhancedCard.TFrame', padding="15")
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        header_frame.columnconfigure(1, weight=1)
        
        # Icon and title in one line
        title_frame = ttk.Frame(header_frame, style='EnhancedCard.TFrame')
        title_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # Compact title
        title_label = tk.Label(title_frame, 
                              text="🚀 COBOL Compiler Studio - Enhanced Cool Edition",
                              font=('Segoe UI', 14, 'bold'),
                              bg=self.colors['bg_medium'],
                              fg=self.colors['accent_cyan'])
        title_label.pack(side=tk.LEFT)
        
        # Compact version badge
        version_label = tk.Label(title_frame, 
                                text="v2.1 Enhanced | M.Tech Project", 
                                font=('Segoe UI', 9),
                                bg=self.colors['bg_medium'],
                                fg=self.colors['text_gray'])
        version_label.pack(side=tk.RIGHT)
        
    def create_enhanced_compile_tab(self):
        """Create compact compilation tab - everything visible"""
        compile_frame = ttk.Frame(self.notebook, padding="15", style='EnhancedCard.TFrame')
        self.notebook.add(compile_frame, text="🔨 Compile")
        
        # Configure grid for 2-column layout
        compile_frame.columnconfigure(0, weight=1)
        compile_frame.columnconfigure(1, weight=1)
        
        # Left column - Files
        left_frame = ttk.LabelFrame(compile_frame, text="📁 Files & Settings", 
                                   style='Enhanced.TLabelframe', padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 8))
        left_frame.columnconfigure(0, weight=1)
        
        # Input file
        ttk.Label(left_frame, text="COBOL Source (.cob):", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        input_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        
        self.compile_input_var = tk.StringVar()
        self.compile_input_entry = ttk.Entry(input_frame, textvariable=self.compile_input_var, 
                                           font=('Consolas', 9), style='Enhanced.TEntry')
        self.compile_input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(input_frame, text="📂", command=self.browse_input_file,
                  style='EnhancedSuccess.TButton', width=3).grid(row=0, column=1)
        
        # Output file
        ttk.Label(left_frame, text="Load Module (.load):", style='EnhancedHeader.TLabel').grid(row=2, column=0, sticky=tk.W, pady=(0, 3))
        
        output_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        output_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(0, weight=1)
        
        self.compile_output_var = tk.StringVar()
        self.compile_output_entry = ttk.Entry(output_frame, textvariable=self.compile_output_var, 
                                            font=('Consolas', 9), style='Enhanced.TEntry')
        self.compile_output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(output_frame, text="💾", command=self.browse_output_file,
                  style='EnhancedSuccess.TButton', width=3).grid(row=0, column=1)
        
        # Options
        options_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        options_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.auto_output_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Auto-generate output", 
                       variable=self.auto_output_var, command=self.toggle_auto_output,
                       style='Enhanced.TCheckbutton').grid(row=0, column=0, sticky=tk.W)
        
        # Right column - Security & Action
        right_frame = ttk.LabelFrame(compile_frame, text="🔒 Security & Action", 
                                    style='Enhanced.TLabelframe', padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(8, 0))
        right_frame.columnconfigure(0, weight=1)
        
        # Passkey
        ttk.Label(right_frame, text="Passkey (8 chars):", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        passkey_frame = ttk.Frame(right_frame, style='EnhancedCard.TFrame')
        passkey_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        passkey_frame.columnconfigure(0, weight=1)
        
        self.compile_passkey_var = tk.StringVar()
        self.compile_passkey_entry = ttk.Entry(passkey_frame, textvariable=self.compile_passkey_var, 
                                             show="*", font=('Consolas', 10), style='Enhanced.TEntry')
        self.compile_passkey_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(passkey_frame, text="🎲", command=self.generate_passkey,
                  style='EnhancedWarning.TButton', width=3).grid(row=0, column=1)
        
        # Show passkey option
        self.show_passkey_var = tk.BooleanVar()
        ttk.Checkbutton(right_frame, text="Show passkey", variable=self.show_passkey_var, 
                       command=self.toggle_passkey_visibility, style='Enhanced.TCheckbutton').grid(row=2, column=0, sticky=tk.W, pady=(0, 15))
        
        # Action section
        action_frame = ttk.Frame(right_frame, style='EnhancedCard.TFrame')
        action_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        action_frame.columnconfigure(0, weight=1)
        
        self.compile_button = ttk.Button(action_frame, text="🚀 COMPILE PROGRAM", 
                                        command=self.compile_program, style='EnhancedPrimary.TButton')
        self.compile_button.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.compile_progress = ttk.Progressbar(action_frame, mode='indeterminate', length=200)
        self.compile_progress.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Bind events
        self.compile_input_var.trace('w', self.update_auto_output)
        
    def create_enhanced_decompile_tab(self):
        """Create compact decompilation tab - everything visible"""
        decompile_frame = ttk.Frame(self.notebook, padding="15", style='EnhancedCard.TFrame')
        self.notebook.add(decompile_frame, text="🔓 Decompile")
        
        # Configure grid for 2-column layout
        decompile_frame.columnconfigure(0, weight=1)
        decompile_frame.columnconfigure(1, weight=1)
        
        # Left column - Files
        left_frame = ttk.LabelFrame(decompile_frame, text="📦 Files & Settings", 
                                   style='Enhanced.TLabelframe', padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 8))
        left_frame.columnconfigure(0, weight=1)
        
        # Input file
        ttk.Label(left_frame, text="Load Module (.load):", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        input_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        
        self.decompile_input_var = tk.StringVar()
        self.decompile_input_entry = ttk.Entry(input_frame, textvariable=self.decompile_input_var, 
                                             font=('Consolas', 9), style='Enhanced.TEntry')
        self.decompile_input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(input_frame, text="📂", command=self.browse_load_file,
                  style='EnhancedSuccess.TButton', width=3).grid(row=0, column=1)
        
        # Output file
        ttk.Label(left_frame, text="Recovered Source (.cob):", style='EnhancedHeader.TLabel').grid(row=2, column=0, sticky=tk.W, pady=(0, 3))
        
        output_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        output_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(0, weight=1)
        
        self.decompile_output_var = tk.StringVar()
        self.decompile_output_entry = ttk.Entry(output_frame, textvariable=self.decompile_output_var, 
                                              font=('Consolas', 9), style='Enhanced.TEntry')
        self.decompile_output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(output_frame, text="💾", command=self.browse_recovered_file,
                  style='EnhancedSuccess.TButton', width=3).grid(row=0, column=1)
        
        # Options
        options_frame = ttk.Frame(left_frame, style='EnhancedCard.TFrame')
        options_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.auto_recover_output_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Auto-generate output", 
                       variable=self.auto_recover_output_var, command=self.toggle_auto_recover_output,
                       style='Enhanced.TCheckbutton').grid(row=0, column=0, sticky=tk.W)
        
        ttk.Button(options_frame, text="ℹ️ Info", command=self.show_load_module_info,
                  style='EnhancedSuccess.TButton').grid(row=0, column=1, sticky=tk.E)
        
        # Right column - Security & Action
        right_frame = ttk.LabelFrame(decompile_frame, text="🔐 Security & Action", 
                                    style='Enhanced.TLabelframe', padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(8, 0))
        right_frame.columnconfigure(0, weight=1)
        
        # Passkey
        ttk.Label(right_frame, text="Passkey (same as compilation):", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        passkey_frame = ttk.Frame(right_frame, style='EnhancedCard.TFrame')
        passkey_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        passkey_frame.columnconfigure(0, weight=1)
        
        self.decompile_passkey_var = tk.StringVar()
        self.decompile_passkey_entry = ttk.Entry(passkey_frame, textvariable=self.decompile_passkey_var, 
                                               show="*", font=('Consolas', 10), style='Enhanced.TEntry')
        self.decompile_passkey_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Show passkey option
        self.show_decompile_passkey_var = tk.BooleanVar()
        ttk.Checkbutton(right_frame, text="Show passkey", variable=self.show_decompile_passkey_var, 
                       command=self.toggle_decompile_passkey_visibility, style='Enhanced.TCheckbutton').grid(row=2, column=0, sticky=tk.W, pady=(0, 15))
        
        # Action section
        action_frame = ttk.Frame(right_frame, style='EnhancedCard.TFrame')
        action_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        action_frame.columnconfigure(0, weight=1)
        
        self.decompile_button = ttk.Button(action_frame, text="🔓 DECOMPILE MODULE", 
                                          command=self.decompile_program, style='EnhancedPrimary.TButton')
        self.decompile_button.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.decompile_progress = ttk.Progressbar(action_frame, mode='indeterminate', length=200)
        self.decompile_progress.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Bind events
        self.decompile_input_var.trace('w', self.update_auto_recover_output)
        
    def create_enhanced_verify_tab(self):
        """Create compact verification tab - everything visible"""
        verify_frame = ttk.Frame(self.notebook, padding="15", style='EnhancedCard.TFrame')
        self.notebook.add(verify_frame, text="🔍 Verify")
        
        # Configure grid for 2-column layout
        verify_frame.columnconfigure(0, weight=1)
        verify_frame.columnconfigure(1, weight=1)
        verify_frame.rowconfigure(1, weight=1)
        
        # Top section - Input and Action
        top_frame = ttk.LabelFrame(verify_frame, text="🔎 Module Verification", 
                                  style='Enhanced.TLabelframe', padding="10")
        top_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        top_frame.columnconfigure(0, weight=2)
        top_frame.columnconfigure(1, weight=1)
        top_frame.columnconfigure(2, weight=1)
        
        # Input file
        ttk.Label(top_frame, text="Load Module (.load):", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        input_frame = ttk.Frame(top_frame, style='EnhancedCard.TFrame')
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        
        self.verify_input_var = tk.StringVar()
        self.verify_input_entry = ttk.Entry(input_frame, textvariable=self.verify_input_var, 
                                          font=('Consolas', 9), style='Enhanced.TEntry')
        self.verify_input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(input_frame, text="📂", command=self.browse_verify_file,
                  style='EnhancedSuccess.TButton', width=3).grid(row=0, column=1)
        
        # Passkey section
        passkey_section = ttk.Frame(top_frame, style='EnhancedCard.TFrame')
        passkey_section.grid(row=0, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N), padx=(5, 5))
        
        ttk.Label(passkey_section, text="Passkey:", style='EnhancedHeader.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 3))
        
        self.verify_passkey_var = tk.StringVar()
        self.verify_passkey_entry = ttk.Entry(passkey_section, textvariable=self.verify_passkey_var, 
                                            show="*", font=('Consolas', 10), style='Enhanced.TEntry', width=12)
        self.verify_passkey_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.show_verify_passkey_var = tk.BooleanVar()
        ttk.Checkbutton(passkey_section, text="Show", variable=self.show_verify_passkey_var, 
                       command=self.toggle_verify_passkey_visibility, style='Enhanced.TCheckbutton').grid(row=2, column=0, sticky=tk.W)
        
        # Action section
        action_section = ttk.Frame(top_frame, style='EnhancedCard.TFrame')
        action_section.grid(row=0, column=2, rowspan=2, sticky=(tk.W, tk.E, tk.N), padx=(5, 0))
        action_section.columnconfigure(0, weight=1)
        
        self.verify_button = ttk.Button(action_section, text="🔍 VERIFY", 
                                       command=self.verify_program, style='EnhancedPrimary.TButton')
        self.verify_button.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.verify_progress = ttk.Progressbar(action_section, mode='indeterminate', length=150)
        self.verify_progress.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Results section
        results_frame = ttk.LabelFrame(verify_frame, text="📋 Verification Results", 
                                      style='Enhanced.TLabelframe', padding="10")
        results_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.verify_results_text = scrolledtext.ScrolledText(results_frame, height=12,
                                                           font=('Consolas', 9),
                                                           bg=self.colors['bg_light'], 
                                                           fg=self.colors['text_white'],
                                                           insertbackground=self.colors['accent_cyan'])
        self.verify_results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def create_enhanced_info_tab(self):
        """Create compact info tab"""
        info_frame = ttk.Frame(self.notebook, padding="15", style='EnhancedCard.TFrame')
        self.notebook.add(info_frame, text="ℹ️ System Info")
        
        info_frame.columnconfigure(0, weight=1)
        info_frame.rowconfigure(0, weight=1)
        
        # System info display
        info_section = ttk.LabelFrame(info_frame, text="🖥️ System Information", 
                                     style='Enhanced.TLabelframe', padding="10")
        info_section.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        info_section.columnconfigure(0, weight=1)
        info_section.rowconfigure(0, weight=1)
        
        self.info_text = scrolledtext.ScrolledText(info_section, height=15,
                                                 font=('Consolas', 9),
                                                 bg=self.colors['bg_light'], 
                                                 fg=self.colors['text_white'],
                                                 insertbackground=self.colors['accent_cyan'])
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Utilities section
        utils_section = ttk.LabelFrame(info_frame, text="🛠️ Utilities", 
                                      style='Enhanced.TLabelframe', padding="10")
        utils_section.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        utils_frame = ttk.Frame(utils_section, style='EnhancedCard.TFrame')
        utils_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(utils_frame, text="🔄 Refresh", 
                  command=self.refresh_system_info, style='EnhancedSuccess.TButton').grid(row=0, column=0, padx=(0, 5))
        
        ttk.Button(utils_frame, text="📄 Sample",
                  command=self.create_sample_program, style='EnhancedSuccess.TButton').grid(row=0, column=1, padx=(0, 5))
        
        ttk.Button(utils_frame, text="🧹 Clear",
                  command=self.clear_logs, style='EnhancedWarning.TButton').grid(row=0, column=2, padx=(0, 5))
        
        ttk.Button(utils_frame, text="📁 Folder",
                  command=self.open_project_folder, style='EnhancedSuccess.TButton').grid(row=0, column=3)
        
    def create_enhanced_status_bar(self, parent):
        """Create enhanced status bar"""
        status_frame = ttk.Frame(parent, style='EnhancedCard.TFrame', padding="8")
        status_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 5))
        status_frame.columnconfigure(1, weight=1)
        
        # Status indicator
        status_icon = tk.Label(status_frame, text="●", font=('Arial', 10),
                              bg=self.colors['bg_medium'], fg=self.colors['accent_green'])
        status_icon.grid(row=0, column=0, padx=(0, 8))
        
        self.status_var = tk.StringVar(value="Ready - Enhanced Cool Edition with Better UX")
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                               font=('Segoe UI', 9), 
                               bg=self.colors['bg_medium'], fg=self.colors['text_gray'])
        status_label.grid(row=0, column=1, sticky=tk.W)
        
        # Version info
        version_label = tk.Label(status_frame, text="Enhanced Cool v2.1 | M.Tech Project",
                                font=('Segoe UI', 8),
                                bg=self.colors['bg_medium'], fg=self.colors['text_dark'])
        version_label.grid(row=0, column=2, sticky=tk.E)
        
    def create_enhanced_log_area(self, parent):
        """Create compact enhanced log area"""
        log_section = ttk.LabelFrame(parent, text="📊 Operation Logs", 
                                    style='Enhanced.TLabelframe', padding="8")
        log_section.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_section.columnconfigure(0, weight=1)
        log_section.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_section, height=6,
                                                font=('Consolas', 8),
                                                bg=self.colors['bg_dark'], 
                                                fg=self.colors['text_gray'],
                                                insertbackground=self.colors['accent_cyan'])
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure colored tags
        self.log_text.tag_configure("success", foreground=self.colors['accent_green'])
        self.log_text.tag_configure("error", foreground=self.colors['accent_red'])
        self.log_text.tag_configure("warning", foreground=self.colors['accent_orange'])
        self.log_text.tag_configure("info", foreground=self.colors['accent_cyan'])
        
    # Event handlers and methods (same as before but fixed)
    
    def browse_input_file(self):
        """Browse for input COBOL file"""
        filename = filedialog.askopenfilename(
            title="Select COBOL Source File",
            filetypes=[("COBOL files", "*.cob"), ("All files", "*.*")]
        )
        if filename:
            self.compile_input_var.set(filename)
            
    def browse_output_file(self):
        """Browse for output file"""
        filename = filedialog.asksaveasfilename(
            title="Save Load Module As",
            filetypes=[("Load module files", "*.load"), ("All files", "*.*")],
            defaultextension=".load"
        )
        if filename:
            self.compile_output_var.set(filename)
            
    def browse_load_file(self):
        """Browse for load module file"""
        filename = filedialog.askopenfilename(
            title="Select Load Module File",
            filetypes=[("Load module files", "*.load"), ("All files", "*.*")]
        )
        if filename:
            self.decompile_input_var.set(filename)
            
    def browse_recovered_file(self):
        """Browse for recovered file"""
        filename = filedialog.asksaveasfilename(
            title="Save Recovered COBOL Source As",
            filetypes=[("COBOL files", "*.cob"), ("All files", "*.*")],
            defaultextension=".cob"
        )
        if filename:
            self.decompile_output_var.set(filename)
            
    def browse_verify_file(self):
        """Browse for verify file"""
        filename = filedialog.askopenfilename(
            title="Select Load Module to Verify",
            filetypes=[("Load module files", "*.load"), ("All files", "*.*")]
        )
        if filename:
            self.verify_input_var.set(filename)
    
    def toggle_passkey_visibility(self):
        """Toggle passkey visibility"""
        if self.show_passkey_var.get():
            self.compile_passkey_entry.configure(show="")
        else:
            self.compile_passkey_entry.configure(show="*")
            
    def toggle_decompile_passkey_visibility(self):
        """Toggle decompile passkey visibility"""
        if self.show_decompile_passkey_var.get():
            self.decompile_passkey_entry.configure(show="")
        else:
            self.decompile_passkey_entry.configure(show="*")
            
    def toggle_verify_passkey_visibility(self):
        """Toggle verify passkey visibility"""
        if self.show_verify_passkey_var.get():
            self.verify_passkey_entry.configure(show="")
        else:
            self.verify_passkey_entry.configure(show="*")
    
    def generate_passkey(self):
        """Generate random passkey"""
        passkey = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        self.compile_passkey_var.set(passkey)
        messagebox.showinfo("Generated Passkey", f"Generated passkey: {passkey}\n\nPlease save this passkey securely!")
    
    def toggle_auto_output(self):
        """Toggle auto output generation"""
        if self.auto_output_var.get():
            self.update_auto_output()
            self.compile_output_entry.configure(state='readonly')
        else:
            self.compile_output_entry.configure(state='normal')
    
    def toggle_auto_recover_output(self):
        """Toggle auto recover output generation"""
        if self.auto_recover_output_var.get():
            self.update_auto_recover_output()
            self.decompile_output_entry.configure(state='readonly')
        else:
            self.decompile_output_entry.configure(state='normal')
    
    def update_auto_output(self, *args):
        """Update auto output filename"""
        if self.auto_output_var.get() and self.compile_input_var.get():
            input_path = Path(self.compile_input_var.get())
            output_path = input_path.with_suffix('.load')
            self.compile_output_var.set(str(output_path))
    
    def update_auto_recover_output(self, *args):
        """Update auto recover output filename"""
        if self.auto_recover_output_var.get() and self.decompile_input_var.get():
            input_path = Path(self.decompile_input_var.get())
            output_path = input_path.with_name(f"{input_path.stem}_recovered.cob")
            self.decompile_output_var.set(str(output_path))
    
    def compile_program(self):
        """Compile COBOL program"""
        input_file = self.compile_input_var.get().strip()
        output_file = self.compile_output_var.get().strip()
        passkey = self.compile_passkey_var.get().strip()
        
        if not input_file or not output_file or not passkey:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        self.compile_button.configure(state='disabled')
        self.compile_progress.start(10)
        self.status_var.set("Compiling...")
        
        def compile_worker():
            try:
                self.compiler.compile_file(input_file, output_file, passkey)
                self.root.after(0, lambda: self.on_compile_success(input_file, output_file))
            except Exception as e:
                self.root.after(0, lambda: self.on_compile_error(str(e)))
        
        thread = threading.Thread(target=compile_worker, daemon=True)
        thread.start()
    
    def on_compile_success(self, input_file, output_file):
        """Handle successful compilation"""
        self.compile_progress.stop()
        self.compile_button.configure(state='normal')
        self.status_var.set("✓ Compilation completed successfully")
        
        self.log_message(f"✓ Compilation successful: {input_file} → {output_file}", "success")
        messagebox.showinfo("Success", f"Compilation completed successfully!\n\nOutput: {output_file}")
    
    def on_compile_error(self, error_msg):
        """Handle compilation error"""
        self.compile_progress.stop()
        self.compile_button.configure(state='normal')
        self.status_var.set("❌ Compilation failed")
        
        self.log_message(f"❌ Compilation failed: {error_msg}", "error")
        messagebox.showerror("Compilation Error", f"Compilation failed:\n\n{error_msg}")
    
    def decompile_program(self):
        """Decompile load module"""
        input_file = self.decompile_input_var.get().strip()
        output_file = self.decompile_output_var.get().strip()
        passkey = self.decompile_passkey_var.get().strip()
        
        if not input_file or not output_file or not passkey:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        self.decompile_button.configure(state='disabled')
        self.decompile_progress.start(10)
        self.status_var.set("Decompiling...")
        
        def decompile_worker():
            try:
                self.decompiler.decompile_file(input_file, output_file, passkey)
                self.root.after(0, lambda: self.on_decompile_success(input_file, output_file))
            except Exception as e:
                self.root.after(0, lambda: self.on_decompile_error(str(e)))
        
        thread = threading.Thread(target=decompile_worker, daemon=True)
        thread.start()
    
    def on_decompile_success(self, input_file, output_file):
        """Handle successful decompilation"""
        self.decompile_progress.stop()
        self.decompile_button.configure(state='normal')
        self.status_var.set("✓ Decompilation completed successfully")
        
        self.log_message(f"✓ Decompilation successful: {input_file} → {output_file}", "success")
        messagebox.showinfo("Success", f"Decompilation completed successfully!\n\nRecovered: {output_file}")
    
    def on_decompile_error(self, error_msg):
        """Handle decompilation error"""
        self.decompile_progress.stop()
        self.decompile_button.configure(state='normal')
        self.status_var.set("❌ Decompilation failed")
        
        self.log_message(f"❌ Decompilation failed: {error_msg}", "error")
        messagebox.showerror("Decompilation Error", f"Decompilation failed:\n\n{error_msg}")
    
    def verify_program(self):
        """Verify load module"""
        input_file = self.verify_input_var.get().strip()
        passkey = self.verify_passkey_var.get().strip()
        
        if not input_file or not passkey:
            messagebox.showerror("Error", "Please select file and enter passkey")
            return
        
        self.verify_button.configure(state='disabled')
        self.verify_progress.start(10)
        self.status_var.set("Verifying...")
        
        def verify_worker():
            try:
                from src.load_module import load_load_module
                # Load the module data first
                load_module_data = load_load_module(input_file)
                # Then verify with the data
                result = self.decompiler.verify_load_module(load_module_data, passkey)
                self.root.after(0, lambda: self.on_verify_success(input_file, result))
            except Exception as e:
                self.root.after(0, lambda: self.on_verify_error(str(e)))
        
        thread = threading.Thread(target=verify_worker, daemon=True)
        thread.start()
    
    def on_verify_success(self, input_file, result):
        """Handle successful verification"""
        self.verify_progress.stop()
        self.verify_button.configure(state='normal')
        self.status_var.set("✓ Verification completed")
        
        # Display results
        self.verify_results_text.delete(1.0, tk.END)
        
        try:
            file_size = os.path.getsize(input_file)
        except:
            file_size = "Unknown"
        
        results = f"""🔍 VERIFICATION REPORT - Enhanced Cool Edition
{'='*60}

📁 FILE INFORMATION:
   Load Module: {input_file}
   File Size: {file_size} bytes

🔐 SECURITY STATUS:
   Passkey Valid: {'✅ YES' if result.get('passkey_valid', False) else '❌ NO'}
   Module Valid: {'✅ YES' if result.get('module_info', {}).get('valid', False) else '❌ NO'}  
   Security OK: {'✅ PASSED' if result.get('security_verified', False) else '❌ FAILED'}

📄 MODULE DETAILS:
   Original File: {result.get('module_info', {}).get('source_filename', 'Unknown')}
   Compile Time: {result.get('module_info', {}).get('compile_time', 'Unknown')}
   Source Lines: {result.get('module_info', {}).get('source_lines', 'Unknown')}
   Hash Algorithm: {result.get('module_info', {}).get('hash_algorithm', 'SHA-256')}

{'🎉 VERIFICATION SUCCESSFUL - Module is authentic and untampered!' if result.get('security_verified', False) else '⚠️ VERIFICATION FAILED - Module may be invalid or corrupted'}

Enhanced Cool Edition - Better UX with Compact Layout
"""
        
        self.verify_results_text.insert(tk.END, results)
        
        if result.get('security_verified', False):
            self.log_message(f"✓ Verification successful: {input_file}", "success")
        else:
            self.log_message(f"❌ Verification failed: {input_file}", "error")
    
    def on_verify_error(self, error_msg):
        """Handle verification error"""
        self.verify_progress.stop()
        self.verify_button.configure(state='normal')
        self.status_var.set("❌ Verification failed")
        
        self.verify_results_text.delete(1.0, tk.END)
        self.verify_results_text.insert(tk.END, f"""❌ VERIFICATION ERROR
{'='*30}

Error Details:
{error_msg}

💡 Troubleshooting Tips:
• Ensure the passkey matches the one used during compilation
• Check if the load module file is corrupted
• Verify file permissions and accessibility

Enhanced Cool Edition - Better Error Handling
""")
        
        self.log_message(f"❌ Verification error: {error_msg}", "error")
    
    def show_load_module_info(self):
        """Show load module info"""
        input_file = self.decompile_input_var.get().strip()
        if not input_file:
            messagebox.showerror("Error", "Please select a load module file first")
            return
        
        try:
            with open(input_file, 'rb') as f:
                data = f.read()
            
            info = f"""📦 Load Module Information

File: {input_file}
Size: {len(data)} bytes
Format: Binary load module with security protection

💡 Note: Detailed information requires the correct passkey.
Use the verification tab with the proper passkey to see full module details including compile time, source filename, and security hash information."""
            
            messagebox.showinfo("Load Module Information", info)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot read load module file:\n\n{e}")
    
    def refresh_system_info(self):
        """Refresh system information"""
        try:
            import platform
            from datetime import datetime
            
            info = f"""🖥️ ENHANCED COOL EDITION - SYSTEM INFORMATION
{'='*65}

🌟 INTERFACE FEATURES:
   Edition: Enhanced Cool v2.1
   Theme: Dark with Neon Accents
   Layout: Compact 2-Column Design
   UX: Improved - All Options Visible
   
🌐 SYSTEM ENVIRONMENT:
   OS: {platform.system()} {platform.release()}
   Architecture: {platform.architecture()[0]}
   Machine: {platform.machine()}
   
🐍 PYTHON ENVIRONMENT:
   Version: {sys.version.split()[0]}
   Executable: {sys.executable}
   
📁 PROJECT STATUS:
   Working Directory: {os.getcwd()}
   GUI Version: Enhanced Cool Edition v2.1
   Project Type: M.Tech Final Year Project
   
⏰ SESSION INFO:
   Current Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
   
🚀 ENHANCED FEATURES:
   ✓ Compact Layout - No Scrolling Required
   ✓ Cool Dark Theme with Better Contrast
   ✓ 2-Column Design for Better Space Usage
   ✓ All Buttons and Options Always Visible
   ✓ Enhanced Error Messages and Guidance
   ✓ Improved User Experience
   
💡 COBOL COMPILER CAPABILITIES:
   • Source Code Compilation (.cob → .load)
   • Load Module Decompilation (.load → .cob)
   • SHA-256 Security Verification
   • 8-Character Passkey Protection
   • Comprehensive Error Reporting
   • Modern GUI with Cool Styling
   
🎯 STATUS: All systems ready - Enhanced UX optimized for productivity!
"""
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, info)
            
            self.log_message("🔄 System information refreshed - Enhanced Cool Edition", "info")
            
        except Exception as e:
            self.log_message(f"❌ Failed to refresh system info: {e}", "error")
    
    def create_sample_program(self):
        """Create sample COBOL program"""
        try:
            sample_content = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. ENHANCED-SAMPLE.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-COUNTER PIC 9(3) VALUE 0.
       01 WS-MESSAGE PIC X(50) VALUE 'Enhanced Cool Edition Sample Program'.
       
       PROCEDURE DIVISION.
       MAIN-PROCESS.
           DISPLAY WS-MESSAGE.
           PERFORM VARYING WS-COUNTER FROM 1 BY 1 UNTIL WS-COUNTER > 3
               DISPLAY 'Enhanced Counter: ' WS-COUNTER
           END-PERFORM.
           DISPLAY 'Enhanced Cool Edition - Better UX!'.
           STOP RUN."""
           
            filename = filedialog.asksaveasfilename(
                title="Save Enhanced Sample Program",
                filetypes=[("COBOL files", "*.cob"), ("All files", "*.*")],
                defaultextension=".cob",
                initialvalue="enhanced_sample.cob"
            )
            
            if filename:
                with open(filename, 'w') as f:
                    f.write(sample_content)
                
                self.log_message(f"📄 Enhanced sample program created: {filename}", "success")
                messagebox.showinfo("Success", f"Enhanced COBOL sample program created:\n{filename}\n\nThis program demonstrates the Enhanced Cool Edition features!")
        
        except Exception as e:
            self.log_message(f"❌ Failed to create sample: {e}", "error")
            messagebox.showerror("Error", f"Failed to create sample program:\n{e}")
    
    def clear_logs(self):
        """Clear all logs"""
        self.log_text.delete(1.0, tk.END)
        self.verify_results_text.delete(1.0, tk.END)
        
        self.log_message("🧹 Logs cleared - Enhanced Cool Edition ready!", "info")
        self.status_var.set("Ready - Enhanced Cool Edition with Better UX")
    
    def open_project_folder(self):
        """Open project folder"""
        try:
            project_path = os.getcwd()
            
            if sys.platform == "win32":
                subprocess.run(f'explorer "{project_path}"')
            elif sys.platform == "darwin":
                subprocess.run(["open", project_path])
            else:
                subprocess.run(["xdg-open", project_path])
            
            self.log_message(f"📁 Opened project folder: {project_path}", "info")
        
        except Exception as e:
            self.log_message(f"❌ Failed to open folder: {e}", "error")
    
    def log_message(self, message, tag="info"):
        """Add message to log"""
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, formatted_message, tag)
        self.log_text.see(tk.END)
    
    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        except Exception as e:
            messagebox.showerror("Fatal Error", f"Application error:\n{e}")
            sys.exit(1)


def main():
    """Main entry point"""
    try:
        app = EnhancedCoolGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start Enhanced Cool Edition:\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()