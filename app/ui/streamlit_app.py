import streamlit as st
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.workflows.research_pipeline import ResearchPipeline
from app.config import config

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.title("⚙️ Configuration")
    st.info(
        f"**Model:** {config.CHAT_MODEL}\n\n"
        f"**Environment:** {'Production' if not config.DEBUG else 'Development'}\n\n"
        f"**Max Results:** {config.ARXIV_MAX_RESULTS}"
    )
    
    if not config.OPENAI_API_KEY or config.OPENAI_API_KEY.strip() == "":
        st.warning("⚠️ No OPENAI_API_KEY found. Using stub data for testing.")
    else:
        st.success("✅ OpenAI API configured")

# Main content
st.title("📚 Multi-Agent Research Assistant")
st.markdown("---")

col1, col2 = st.columns([3, 1])
with col1:
    query = st.text_input("Enter your research query:", placeholder="e.g., Deep Learning in Medical Imaging")

with col2:
    st.markdown("")  # Spacing
    run_button = st.button("🚀 Run Pipeline", use_container_width=True)

if run_button:
    if not query.strip():
        st.warning("⚠️ Please enter a research query.")
    else:
        st.markdown("---")
        try:
            with st.spinner("🔄 Fetching papers and generating summary..."):
                pipeline = ResearchPipeline()
                summary = pipeline.fetch_and_process(query)
            
            st.success("✅ Pipeline completed!")
            # Show fallback banner if embeddings or summarization used fallback
            fallback_msgs = []
            try:
                if getattr(pipeline.embedder, 'used_fallback', False):
                    reason = getattr(pipeline.embedder, 'last_fallback_reason', '')
                    fallback_msgs.append(f"Embeddings fallback: {reason or 'unknown reason'}")
            except Exception:
                pass
            try:
                if getattr(pipeline.summarize_agent, 'used_fallback', False):
                    reason = getattr(pipeline.summarize_agent, 'last_fallback_reason', '')
                    fallback_msgs.append(f"Summarization fallback: {reason or 'unknown reason'}")
            except Exception:
                pass

            if fallback_msgs:
                st.warning("⚠️ Some components used fallback behavior:\n" + "\n".join(fallback_msgs))

            st.markdown("### 📝 Summary")
            st.markdown(summary)
            
            # Download options
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📥 Download as Text"):
                    st.download_button(
                        label="Download Summary (TXT)",
                        data=summary,
                        file_name="summary.txt",
                        mime="text/plain"
                    )
            
        except Exception as e:
            st.error(f"❌ Error running pipeline: {str(e)}")
            if config.DEBUG:
                st.exception(e)
