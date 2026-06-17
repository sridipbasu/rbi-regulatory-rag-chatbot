import streamlit as st
import os
from main import get_response, vector_store

# Set Page Config with clean title
st.set_page_config(
    page_title="RBI Regulatory KYC Portal", 
    page_icon=None, 
    layout="centered"
)

# Custom Light Theme Styles
st.markdown(
    """
    <style>
    /* Main Background, Header, and Footer global overrides */
    .stApp {
        background-color: #faf7f2 !important;
        color: #000000 !important;
    }
    header, [data-testid="stHeader"] {
        background-color: #faf7f2 !important;
        border-bottom: 1px solid #e6dec9;
    }
    footer, [data-testid="stFooter"] {
        background-color: #faf7f2 !important;
        color: #475569 !important;
    }
    .block-container {
        background-color: #faf7f2 !important;
    }
    
    /* Indian Flag Top Strip */
    .flag-strip {
        display: flex;
        height: 6px;
        width: 100%;
        margin-top: -60px;
        margin-bottom: 20px;
        border-radius: 3px;
        overflow: hidden;
    }
    .flag-saffron { flex: 1; background-color: #FF9933; }
    .flag-white { flex: 1; background-color: #FFFFFF; }
    .flag-green { flex: 1; background-color: #138808; }
    
    /* Header Typography styling */
    .rbi-header-container {
        border-bottom: 3px double #b89047;
        padding-bottom: 15px;
        margin-bottom: 25px;
    }
    
    .rbi-title-hindi {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0f2942;
        font-family: 'Noto Serif Devnagari', 'Noto Serif', serif;
        line-height: 1.1;
        margin-bottom: 2px;
    }
    
    .rbi-title-english {
        font-size: 1.35rem;
        font-weight: 800;
        color: #0f2942;
        font-family: 'Inter', sans-serif;
        letter-spacing: 0.5px;
        line-height: 1.1;
        margin-bottom: 4px;
    }
    
    .rbi-subtitle {
        font-size: 0.82rem;
        font-weight: 600;
        color: #b89047;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-family: 'Inter', sans-serif;
    }
    
    .portal-tagline {
        font-size: 0.95rem;
        color: #475569;
        font-style: italic;
        margin-top: 5px;
    }

    /* Badges Bar */
    .badge-bar {
        display: flex;
        gap: 8px;
        margin-bottom: 20px;
    }
    
    .rbi-badge {
        background-color: #fcfbfa;
        color: #334155;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 700;
        border: 1px solid #e6dec9;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Sidebar Light Theme Styles */
    section[data-testid="stSidebar"] {
        background-color: #f4efe6 !important;
        color: #0f172a !important;
        border-right: 1px solid #e6dec9;
    }
    
    section[data-testid="stSidebar"] hr {
        border-color: #e6dec9 !important;
    }
    
    section[data-testid="stSidebar"] .sidebar-card {
        background-color: #ffffff;
        padding: 12px;
        border-radius: 6px;
        border: 1px solid #e6dec9;
        margin-bottom: 12px;
    }
    
    section[data-testid="stSidebar"] .sidebar-card-title {
        color: #1e3a8a;
        font-weight: 700;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
        border-bottom: 1px solid #e2e8f0;
        padding-bottom: 4px;
    }
    
    section[data-testid="stSidebar"] .sidebar-card-content {
        color: #475569;
        font-size: 0.75rem;
        line-height: 1.4;
    }
    
    section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] p {
        color: #0f172a !important;
    }

    /* Force black readable text inside chat bubbles */
    [data-testid="stChatMessage"] {
        color: #000000 !important;
        background-color: #ffffff !important;
        border: 1px solid #e6dec9;
    }
    [data-testid="stChatMessage"] p, 
    [data-testid="stChatMessage"] li, 
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] div {
        color: #000000 !important;
    }

    /* Regulatory Material Cards */
    .regulation-card {
        background-color: #ffffff;
        padding: 16px;
        border-radius: 6px;
        border-left: 4px solid #b89047;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 20px;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        border-bottom: 1px solid #e2e8f0;
    }
    
    .regulation-title {
        font-weight: 700;
        color: #0f2942;
        font-size: 0.95rem;
        margin-bottom: 4px;
    }
    
    .regulation-meta {
        font-size: 0.72rem;
        color: #64748b;
        margin-bottom: 10px;
        font-weight: 500;
    }
    
    .regulation-desc {
        font-size: 0.8rem;
        color: #334155;
        line-height: 1.5;
    }
    
    /* Disclaimer Banner at the bottom */
    .disclaimer-banner {
        background-color: #fffbeb;
        color: #78350f;
        padding: 12px 16px;
        border-radius: 6px;
        border: 1px solid #fef3c7;
        font-size: 0.75rem;
        line-height: 1.4;
        margin-top: 40px;
        text-align: justify;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 1. Indian Flag Top Strip
st.markdown(
    """
    <div class="flag-strip">
        <div class="flag-saffron"></div>
        <div class="flag-white"></div>
        <div class="flag-green"></div>
    </div>
    """,
    unsafe_allow_html=True
)

# 2. Portal Header Layout
hdr_col1, hdr_col2 = st.columns([1, 5])
with hdr_col1:
    if os.path.exists("rbi_crest_logo.png"):
        st.image("rbi_crest_logo.png", width=85)
    else:
        st.write("[Logo]")
with hdr_col2:
    st.markdown(
        """
        <div class="rbi-header-container">
            <div class="rbi-title-hindi">भारतीय रिज़र्व बैंक</div>
            <div class="rbi-title-english">RESERVE BANK OF INDIA</div>
            <div class="rbi-subtitle">Regulatory KYC Intelligence Portal</div>
            <div class="portal-tagline">Official Q and A Portal for Master Directions and Amendments</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# 3. Badges bar
st.markdown(
    """
    <div class="badge-bar">
        <span class="rbi-badge">Bilingual Indexing Enabled</span>
        <span class="rbi-badge">Strict Verification</span>
        <span class="rbi-badge">Gemini 2.5 Flash</span>
    </div>
    """,
    unsafe_allow_html=True
)

# Load database counts
try:
    num_docs = len([f for f in os.listdir("RBI_data") if f.endswith(".pdf")])
except Exception:
    num_docs = 0

try:
    num_chunks = vector_store._collection.count()
except Exception:
    num_chunks = 0

# 4. Sidebar configuration with light theme styling
with st.sidebar:
    st.markdown("### Portal Registry")
    st.markdown(
        """
        <div class="sidebar-card">
            <div class="sidebar-card-title">Portal Function</div>
            <div class="sidebar-card-content">
                Queries are cross-referenced semantically against official amendment documents. 
                Answers are backed by verifiable page-level document citations.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("#### Document Library")
    if num_docs > 0:
        for f in os.listdir("RBI_data"):
            if f.endswith(".pdf"):
                short_name = f if len(f) < 40 else f[:37] + "..."
                st.caption(f"- {short_name}")
    else:
        st.warning("No documents loaded.")

    # Reset chat button
    st.markdown("---")
    if st.button("Reset Q and A Session", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_retrieved_docs = []
        st.session_state.last_retrieved_info = []
        st.rerun()

    # Click-to-copy Test Questions
    st.markdown("---")
    with st.sidebar.expander("Copyable Audit Queries"):
        sample_qs = [
            "What changes were introduced in the 2025 KYC amendment regarding onboarding or periodic updation of KYC for Persons with Disabilities (PwDs)?",
            "What is the threshold for carrying out customer due diligence (CDD) on occasional transactions as per the 2025 amendment?",
            "What authentication method was explicitly added to Explanation 2 of paragraph 16 in the 2025 amendment?",
            "How has the designation of the Central Nodal Officer for the implementation of Section 51A of the UAPA changed in the November 2024 amendment?",
            "Explain the UCIC level Customer Due Diligence (CDD) rule introduced in the November 2024 amendment.",
            "What is the timeframe within which an RE must upload or update KYC data to the Central KYC Records Registry (CKYCR) after obtaining updated information from a customer, according to the November 2024 amendment?",
            "What new section was added to the Master Direction on KYC in the October 17, 2023 amendment?",
            "Describe the video-based customer identification process (V-CIP) infrastructure requirements regarding the location of technology infrastructure and data storage, according to the May 10, 2021 amendment.",
            "What is the periodicity for periodic updation of KYC for high, medium, and low-risk customers under the May 10, 2021 amendment?",
            "When did the RBI extend the CKYCR (Central KYC Records Registry) requirement to Legal Entities (LEs), and what is the date after which LE accounts opened must have their KYC data uploaded to CKYCR?"
        ]
        for idx, q in enumerate(sample_qs, 1):
            st.markdown(f"**Audit Query {idx}:**")
            st.code(q, language="text")

    # Debug Panel
    st.markdown("---")
    st.markdown("### Portal Metrics and Logs")
    col1, col2 = st.columns(2)
    col1.metric("Ref. PDFs", num_docs)
    col2.metric("Index Chunks", num_chunks)
    
    if "last_retrieved_info" in st.session_state and st.session_state.last_retrieved_info:
        with st.expander("Retrieve Logs and Scores", expanded=False):
            for i, info in enumerate(st.session_state.last_retrieved_info):
                doc = info["document"]
                score = info["score"]
                fname = doc.metadata.get("filename", os.path.basename(doc.metadata.get("source", "unknown")))
                page = doc.metadata.get("page", 0) + 1
                st.markdown(f"**Chunk {i+1}** (Page {page}) — *Score:* `{score:.4f}`:")
                st.caption(f"`{fname}`")
                st.text_area(f"Snippet:", value=doc.page_content[:250] + "...", height=80, disabled=True, key=f"chunk_{i}")
    else:
        st.info("Log parameters will show here after query submission.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat messages with custom SVG avatars
for role, message in st.session_state.messages:
    avatar_path = "user_avatar.svg" if role == "user" else "🍞"
    with st.chat_message(role, avatar=avatar_path):
        st.write(message)

# 5. Landing content when session is blank
if not st.session_state.messages:
    st.markdown("### Official Index Materials")
    st.markdown(
        """
        <div class="regulation-card">
            <div class="regulation-title">Master Direction - Know Your Customer (KYC) Direction, 2016 (Amended up to 2025)</div>
            <div class="regulation-meta">Department of Regulation, Reserve Bank of India</div>
            <div class="regulation-desc">
                This portal is indexed with all recent amendment circulars issued by the RBI, including guidelines on the 
                Video-based Customer Identification Process (V-CIP), Section 51A procedures under the Unlawful Activities (Prevention) Act, 
                and guidelines for onboardings involving Persons with Disabilities (PwDs).
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(
            """
            <div style="background-color: #eff6ff; padding: 12px; border-radius: 6px; border: 1px solid #bfdbfe; font-size: 0.8rem; color: #1e3a8a; line-height: 1.4;">
                <b>Secure and Formal</b><br/>
                All queries are referenced strictly against the uploaded document library, blocking generic hallucinations.
            </div>
            """,
            unsafe_allow_html=True
        )
    with col_b:
        st.markdown(
            """
            <div style="background-color: #ecfdf5; padding: 12px; border-radius: 6px; border: 1px solid #a7f3d0; font-size: 0.8rem; color: #065f46; line-height: 1.4;">
                <b>Metadata Citations</b><br/>
                All successfully retrieved answers list source document filenames and page numbers.
            </div>
            """,
            unsafe_allow_html=True
        )

# Separator for input field spacing
st.markdown("---")

# Input field (Always at bottom)
question = st.chat_input("Enter your audit query...")

if question and question.strip():
    # Save user message
    st.session_state.messages.append(("user", question))
    
    with st.chat_message("user", avatar="user_avatar.svg"):
        st.write(question)

    with st.spinner("Retrieving from regulatory database and referencing..."):
        try:
            result = get_response(question)
            answer = result["answer"]
            st.session_state.last_retrieved_docs = result["source_documents"]
            st.session_state.last_retrieved_info = result["retrieved_info"]
        except Exception as e:
            answer = f"Error processing query: {str(e)}"
            st.session_state.last_retrieved_docs = []
            st.session_state.last_retrieved_info = []

    # Save assistant message
    st.session_state.messages.append(("assistant", answer))

    with st.chat_message("assistant", avatar="🍞"):
        st.write(answer)
        
    st.rerun()

# 6. Disclaimer Banner (Footer)
st.markdown(
    """
    <div class="disclaimer-banner">
        <b>DISCLAIMER:</b> This AI-powered portal is an information retrieval system designed to assist users in searching 
        and querying the Reserve Bank of India (RBI) KYC Master Directions and Amendment circulars. 
        Responses generated here are for reference and auditing support only and do not constitute formal legal counsel or 
        binding regulatory compliance advice. Users are advised to verify the cited sections against the official RBI Gazettes.
    </div>
    """,
    unsafe_allow_html=True
)
