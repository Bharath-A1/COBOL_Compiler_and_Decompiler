"""
COBOL Compiler Web Interface - Streamlit Edition
Modern, responsive web-based GUI for M.Tech project
"""

import streamlit as st
import sys
import os
import io
import time
from pathlib import Path
import tempfile
from typing import Optional

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.compiler import COBOLCompiler, CompilationError
from src.decompiler import COBOLDecompiler, DecompilationError
from src.security import SecurityManager
from src.load_module import load_load_module

# Page configuration
st.set_page_config(
    page_title="COBOL Compiler Studio",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #1e3a8a, #3b82f6);
        color: white;
        margin-bottom: 2rem;
        border-radius: 10px;
    }
    
    .success-box {
        padding: 1rem;
        background-color: #d1fae5;
        border: 1px solid #10b981;
        border-radius: 8px;
        color: #065f46;
    }
    
    .error-box {
        padding: 1rem;
        background-color: #fee2e2;
        border: 1px solid #ef4444;
        border-radius: 8px;
        color: #991b1b;
    }
    
    .info-box {
        padding: 1rem;
        background-color: #dbeafe;
        border: 1px solid #3b82f6;
        border-radius: 8px;
        color: #1e40af;
    }
    
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #3b82f6, #1e3a8a);
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'compiler' not in st.session_state:
        st.session_state.compiler = COBOLCompiler()
    if 'decompiler' not in st.session_state:
        st.session_state.decompiler = COBOLDecompiler()
    if 'security_manager' not in st.session_state:
        st.session_state.security_manager = SecurityManager()

def show_header():
    """Display the main header"""
    st.markdown("""
    <div class="main-header">
        <h1>🚀 COBOL Compiler Studio</h1>
        <h3>Modern Web Interface - M.Tech Final Year Project</h3>
        <p>Streamlit Edition - Professional & Responsive</p>
    </div>
    """, unsafe_allow_html=True)

def compile_tab():
    """COBOL Compilation Interface"""
    st.header("🔨 COBOL Compilation")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 Source Code")
        
        # File upload option
        uploaded_file = st.file_uploader(
            "Upload COBOL Source File (.cob)",
            type=['cob', 'txt'],
            help="Select a COBOL source file to compile"
        )
        
        # Text area for direct input
        source_code = st.text_area(
            "Or Enter COBOL Code Directly:",
            height=300,
            placeholder="""       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO-WORLD.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MESSAGE PIC X(30) VALUE 'Hello from COBOL!'.
       
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY WS-MESSAGE.
           STOP RUN."""
        )
        
        # Use uploaded file content if available
        if uploaded_file is not None:
            source_code = uploaded_file.read().decode('utf-8')
            st.success(f"✅ Loaded file: {uploaded_file.name}")
    
    with col2:
        st.subheader("🔐 Security Settings")
        
        passkey = st.text_input(
            "Passkey (8 characters)",
            type="password",
            max_chars=8,
            help="8-character alphanumeric passkey for security"
        )
        
        show_passkey = st.checkbox("Show passkey")
        if show_passkey and passkey:
            st.code(passkey)
        
        if st.button("🎲 Generate Random Passkey"):
            import random
            import string
            random_passkey = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            st.session_state.generated_passkey = random_passkey
            st.success(f"Generated: `{random_passkey}`")
            st.info("💡 Copy this passkey - you'll need it for decompilation and verification!")
        
        # Output filename
        output_filename = st.text_input(
            "Output filename",
            value="compiled_program.load",
            help="Name for the compiled load module"
        )
    
    # Compilation button
    st.divider()
    
    if st.button("🚀 COMPILE PROGRAM", type="primary", use_container_width=True):
        if not source_code.strip():
            st.error("❌ Please provide COBOL source code")
        elif not passkey or len(passkey) != 8:
            st.error("❌ Please provide a valid 8-character passkey")
        else:
            compile_program(source_code, output_filename, passkey)

def compile_program(source_code: str, output_filename: str, passkey: str):
    """Compile COBOL program"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Create temporary source file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cob', delete=False) as temp_file:
            temp_file.write(source_code)
            temp_source = temp_file.name
        
        status_text.text("🔄 Step 1/5: Performing lexical analysis...")
        progress_bar.progress(20)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 2/5: Performing syntax analysis...")
        progress_bar.progress(40)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 3/5: Generating intermediate representation...")
        progress_bar.progress(60)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 4/5: Generating security hash...")
        progress_bar.progress(80)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 5/5: Creating protected load module...")
        progress_bar.progress(100)
        
        # Perform actual compilation
        result = st.session_state.compiler.compile_file(temp_source, output_filename, passkey)
        
        # Success message
        st.markdown("""
        <div class="success-box">
            <h4>🎉 Compilation Successful!</h4>
            <ul>
                <li><strong>Output:</strong> {}</li>
                <li><strong>Size:</strong> {} bytes</li>
                <li><strong>Time:</strong> {:.3f} seconds</li>
                <li><strong>Security:</strong> SHA-256 hash embedded</li>
            </ul>
        </div>
        """.format(
            result['output_file'],
            result['load_module_size'],
            result['statistics']['compile_time']
        ), unsafe_allow_html=True)
        
        # Download button for compiled file
        if os.path.exists(output_filename):
            with open(output_filename, 'rb') as f:
                st.download_button(
                    label="📥 Download Compiled Module",
                    data=f.read(),
                    file_name=output_filename,
                    mime="application/octet-stream"
                )
        
        # Cleanup
        os.unlink(temp_source)
        
    except Exception as e:
        st.markdown(f"""
        <div class="error-box">
            <h4>❌ Compilation Failed</h4>
            <p>{str(e)}</p>
        </div>
        """, unsafe_allow_html=True)

def decompile_tab():
    """Load Module Decompilation Interface"""
    st.header("🔓 Load Module Decompilation")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📦 Load Module")
        
        # File upload
        uploaded_module = st.file_uploader(
            "Upload Load Module (.load)",
            type=['load'],
            help="Select a compiled load module to decompile"
        )
        
        if uploaded_module is not None:
            st.success(f"✅ Loaded module: {uploaded_module.name} ({len(uploaded_module.read())} bytes)")
            uploaded_module.seek(0)  # Reset file pointer
    
    with col2:
        st.subheader("🔐 Security")
        
        decompile_passkey = st.text_input(
            "Passkey (same as compilation)",
            type="password",
            max_chars=8,
            help="Enter the passkey used during compilation"
        )
        
        show_decompile_passkey = st.checkbox("Show passkey", key="decompile_show")
        if show_decompile_passkey and decompile_passkey:
            st.code(decompile_passkey)
        
        output_source_name = st.text_input(
            "Output filename",
            value="recovered_source.cob",
            help="Name for the recovered COBOL source"
        )
    
    # Decompilation button
    st.divider()
    
    if st.button("🔓 DECOMPILE MODULE", type="primary", use_container_width=True):
        if uploaded_module is None:
            st.error("❌ Please upload a load module file")
        elif not decompile_passkey or len(decompile_passkey) != 8:
            st.error("❌ Please provide the 8-character passkey")
        else:
            decompile_module(uploaded_module, output_source_name, decompile_passkey)

def decompile_module(uploaded_module, output_source_name: str, passkey: str):
    """Decompile load module"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.load') as temp_file:
            temp_file.write(uploaded_module.read())
            temp_module_path = temp_file.name
        
        status_text.text("🔄 Step 1/5: Extracting security metadata...")
        progress_bar.progress(20)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 2/5: Verifying passkey...")
        progress_bar.progress(40)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 3/5: Parsing load module...")
        progress_bar.progress(60)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 4/5: Reconstructing COBOL source...")
        progress_bar.progress(80)
        time.sleep(0.5)
        
        status_text.text("🔄 Step 5/5: Validating reconstructed code...")
        progress_bar.progress(100)
        
        # Perform actual decompilation
        result = st.session_state.decompiler.decompile_file(temp_module_path, output_source_name, passkey)
        
        # Success message
        st.markdown("""
        <div class="success-box">
            <h4>🎉 Decompilation Successful!</h4>
            <ul>
                <li><strong>Output:</strong> {}</li>
                <li><strong>Size:</strong> {} bytes</li>
                <li><strong>Lines Recovered:</strong> {}</li>
                <li><strong>Time:</strong> {:.3f} seconds</li>
            </ul>
        </div>
        """.format(
            result['output_file'],
            result['source_file_size'],
            result['statistics']['source_lines_recovered'],
            result['statistics']['decompile_time']
        ), unsafe_allow_html=True)
        
        # Show recovered source code
        if os.path.exists(output_source_name):
            with open(output_source_name, 'r') as f:
                recovered_code = f.read()
            
            st.subheader("📄 Recovered COBOL Source Code")
            st.code(recovered_code, language='cobol')
            
            # Download button
            st.download_button(
                label="📥 Download Recovered Source",
                data=recovered_code,
                file_name=output_source_name,
                mime="text/plain"
            )
        
        # Cleanup
        os.unlink(temp_module_path)
        
    except Exception as e:
        st.markdown(f"""
        <div class="error-box">
            <h4>❌ Decompilation Failed</h4>
            <p>{str(e)}</p>
        </div>
        """, unsafe_allow_html=True)

def verify_tab():
    """Module Verification Interface"""
    st.header("🔍 Module Verification")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📦 Load Module")
        
        # File upload
        verify_module = st.file_uploader(
            "Upload Load Module to Verify",
            type=['load'],
            help="Select a load module to verify its authenticity"
        )
        
        if verify_module is not None:
            st.success(f"✅ Module ready: {verify_module.name} ({len(verify_module.read())} bytes)")
            verify_module.seek(0)  # Reset file pointer
    
    with col2:
        st.subheader("🔐 Authentication")
        
        verify_passkey = st.text_input(
            "Passkey",
            type="password",
            max_chars=8,
            help="Enter the passkey to verify module authenticity",
            key="verify_passkey"
        )
        
        show_verify_passkey = st.checkbox("Show passkey", key="verify_show")
        if show_verify_passkey and verify_passkey:
            st.code(verify_passkey)
    
    # Verification button
    st.divider()
    
    if st.button("🔍 VERIFY MODULE", type="primary", use_container_width=True):
        if verify_module is None:
            st.error("❌ Please upload a load module to verify")
        elif not verify_passkey or len(verify_passkey) != 8:
            st.error("❌ Please provide the 8-character passkey")
        else:
            verify_module_authenticity(verify_module, verify_passkey)

def verify_module_authenticity(verify_module, passkey: str):
    """Verify module authenticity"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        status_text.text("🔄 Loading module data...")
        progress_bar.progress(33)
        time.sleep(0.3)
        
        status_text.text("🔄 Verifying passkey and security...")
        progress_bar.progress(66)
        time.sleep(0.3)
        
        status_text.text("🔄 Extracting module information...")
        progress_bar.progress(100)
        time.sleep(0.3)
        
        # Load module data
        module_data = verify_module.read()
        
        # Perform verification
        result = st.session_state.decompiler.verify_load_module(module_data, passkey)
        
        # Display results
        st.subheader("📋 Verification Results")
        
        # Security status
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if result.get('passkey_valid', False):
                st.success("🔑 Passkey Valid")
            else:
                st.error("🔑 Passkey Invalid")
        
        with col2:
            if result.get('module_info', {}).get('valid', False):
                st.success("📦 Module Valid")
            else:
                st.error("📦 Module Invalid")
        
        with col3:
            if result.get('security_verified', False):
                st.success("🔒 Security OK")
            else:
                st.error("🔒 Security Failed")
        
        # Module details (if verification successful)
        if result.get('security_verified', False):
            module_info = result.get('module_info', {})
            
            st.markdown("""
            <div class="success-box">
                <h4>🎉 Verification Successful!</h4>
                <p><strong>Module is authentic and untampered</strong></p>
            </div>
            """, unsafe_allow_html=True)
            
            # Detailed information
            st.subheader("📄 Module Information")
            
            info_col1, info_col2 = st.columns(2)
            
            with info_col1:
                st.metric("Original File", module_info.get('source_filename', 'Unknown'))
                st.metric("Source Lines", module_info.get('source_lines', 'Unknown'))
            
            with info_col2:
                st.metric("Compile Time", module_info.get('compile_time', 'Unknown'))
                st.metric("Hash Algorithm", module_info.get('hash_algorithm', 'SHA-256'))
        
        else:
            st.markdown("""
            <div class="error-box">
                <h4>❌ Verification Failed</h4>
                <p>Module may be invalid, corrupted, or passkey is incorrect</p>
            </div>
            """, unsafe_allow_html=True)
        
    except Exception as e:
        st.markdown(f"""
        <div class="error-box">
            <h4>❌ Verification Error</h4>
            <p>{str(e)}</p>
        </div>
        """, unsafe_allow_html=True)

def system_info_tab():
    """System Information"""
    st.header("ℹ️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🖥️ System Environment")
        
        import platform
        from datetime import datetime
        
        st.info(f"""
        **Operating System:** {platform.system()} {platform.release()}  
        **Architecture:** {platform.architecture()[0]}  
        **Machine:** {platform.machine()}  
        **Python Version:** {sys.version.split()[0]}  
        **Current Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """)
        
        st.subheader("🚀 Application Info")
        st.success("""
        **Interface:** Streamlit Web Edition  
        **Version:** 2.0 - M.Tech Edition  
        **Theme:** Modern Responsive Design  
        **Status:** All systems operational  
        """)
    
    with col2:
        st.subheader("🔧 Compiler Features")
        
        st.write("**✅ Supported Operations:**")
        st.write("• COBOL Source Compilation (.cob → .load)")
        st.write("• Load Module Decompilation (.load → .cob)")
        st.write("• Module Authenticity Verification")
        st.write("• SHA-256 Security Protection")
        st.write("• 8-Character Passkey System")
        
        st.subheader("📊 Current Statistics")
        
        # Check if examples exist
        examples_dir = Path("examples")
        if examples_dir.exists():
            example_files = list(examples_dir.glob("*.cob"))
            st.metric("Sample Programs", len(example_files))
        
        # Check load modules
        load_modules = list(Path(".").glob("*.load"))
        st.metric("Load Modules Available", len(load_modules))

def sidebar():
    """Sidebar with navigation and quick actions"""
    st.sidebar.title("🚀 COBOL Compiler")
    st.sidebar.markdown("**Streamlit Web Edition**")
    
    st.sidebar.divider()
    
    # Quick actions
    st.sidebar.subheader("⚡ Quick Actions")
    
    if st.sidebar.button("📄 Create Sample Program", use_container_width=True):
        create_sample_program()
    
    if st.sidebar.button("🧹 Clear Cache", use_container_width=True):
        st.cache_data.clear()
        st.sidebar.success("Cache cleared!")
    
    st.sidebar.divider()
    
    # Test files info
    st.sidebar.subheader("📁 Available Test Files")
    
    load_files = list(Path(".").glob("*.load"))
    if load_files:
        for file in load_files:
            st.sidebar.write(f"📦 {file.name}")
    else:
        st.sidebar.write("No .load files found")
    
    st.sidebar.divider()
    
    # Tips
    st.sidebar.subheader("💡 Tips")
    st.sidebar.info("""
    **For Testing:**
    • Use hello2.load with passkey: test1233
    • Or hello.load with passkey: test1234
    
    **Remember:**
    • Passkeys must be exactly 8 characters
    • Use same passkey for compile/decompile
    • Verify modules after compilation
    """)

def create_sample_program():
    """Create a sample COBOL program"""
    sample_code = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. STREAMLIT-DEMO.
       AUTHOR. M-TECH-STUDENT.
       
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MESSAGE    PIC X(40) VALUE 'Hello from Streamlit COBOL Compiler!'.
       01 WS-COUNTER    PIC 9(3) VALUE 001.
       01 WS-VERSION    PIC X(20) VALUE 'Streamlit Edition v2.0'.
       
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           DISPLAY 'COBOL Compiler - Streamlit Web Edition'.
           DISPLAY '======================================'.
           DISPLAY WS-MESSAGE.
           DISPLAY 'Version: ' WS-VERSION.
           MOVE 42 TO WS-COUNTER.
           DISPLAY 'Demo Counter: ' WS-COUNTER.
           DISPLAY 'M.Tech Final Year Project - Web Interface'.
           STOP RUN."""
    
    # Save sample program
    with open("streamlit_sample.cob", "w") as f:
        f.write(sample_code)
    
    st.sidebar.success("✅ Created streamlit_sample.cob")

def main():
    """Main application"""
    initialize_session_state()
    
    # Header
    show_header()
    
    # Sidebar
    sidebar()
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔨 Compile", "🔓 Decompile", "🔍 Verify", "ℹ️ System Info"])
    
    with tab1:
        compile_tab()
    
    with tab2:
        decompile_tab()
    
    with tab3:
        verify_tab()
    
    with tab4:
        system_info_tab()
    
    # Footer
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #64748b; padding: 1rem;">
        🎓 M.Tech Final Year Project | COBOL Compiler with Web Interface<br>
        Built with Streamlit | Modern • Responsive • Professional
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()