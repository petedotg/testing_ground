import streamlit as st
from docx import Document
import io
import hashlib
import difflib

# --- PAGE SETUP ---
st.set_page_config(page_title="DocuGen Pro", page_icon="🛠️", layout="wide")

def get_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()

def get_text_list(file_bytes):
    doc = Document(io.BytesIO(file_bytes))
    return [p.text.strip() for p in doc.paragraphs if p.text.strip()]

# --- NAVIGATION ---
tab1, tab2 = st.tabs(["🏗️ Generate Document", "🔍 Compare Files"])

# --- TAB 1: GENERATION ---
with tab1:
    st.header("Document Generator")
    col1, col2 = st.columns(2)
    
    with col1:
        client_name = st.text_input("Client Name", "Acme Corp")
        project_type = st.selectbox("Type", ["Audit", "Consulting", "Support"])
    
    with col2:
        fix_punctuation = st.toggle("Apply Punctuation Fixes", value=True)
        remove_row = st.toggle("Remove Optional Table Row", value=False)

    if st.button("Build Document"):
        doc = Document()
        doc.add_heading(f"{project_type} Report", 0)
        
        text = f"Prepared for {client_name}.." if not fix_punctuation else f"Prepared for {client_name}."
        doc.add_paragraph(text)
        
        table = doc.add_table(rows=2, cols=1)
        table.cell(0,0).text = "Core Deliverables"
        table.cell(1,0).text = "Optional Add-ons"
        
        if remove_row:
            row = table.rows[1]
            row._element.getparent().remove(row._element)
            
        buf = io.BytesIO()
        doc.save(buf)
        
        st.success("Document ready!")
        st.download_button("Download .docx", buf.getvalue(), "generated_doc.docx")

# --- TAB 2: COMPARISON ---
with tab2:
    st.header("File Comparator")
    st.write("Upload two files to check for differences in binary fingerprint and text content.")
    
    c1, c2 = st.columns(2)
    file_a = c1.file_uploader("Upload File A (Reference)", type="docx")
    file_b = c2.file_uploader("Upload File B (New)", type="docx")
    
    if file_a and file_b:
        if st.button("Run Comparison"):
            bytes_a = file_a.read()
            bytes_b = file_b.read()
            
            # 1. Binary Check
            hash_a = get_hash(bytes_a)
            hash_b = get_hash(bytes_b)
            
            if hash_a == hash_b:
                st.success("✅ Files are binary identical.")
            else:
                st.warning("⚠️ Files differ at the binary level (likely metadata).")
                
                # 2. Text Check
                text_a = get_text_list(bytes_a)
                text_b = get_text_list(bytes_b)
                
                if text_a == text_b:
                    st.info("ℹ️ The text content is identical.")
                else:
                    st.error("❌ Text content differences found:")
                    
                    diff = difflib.ndiff(text_a, text_b)
                    diff_output = []
                    for line in diff:
                        if line.startswith("- "):
                            diff_output.append(f":red[{line}]")
                        elif line.startswith("+ "):
                            diff_output.append(f":green[{line}]")
                        elif not line.startswith("? "):
                            diff_output.append(f"  {line}")
                    
                    st.code("\n".join(diff_output), language="diff")