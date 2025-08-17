import streamlit as st
import os
from youtube_summarizer import YouTubeSummarizer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #FF0000;
        text-align: center;
        margin-bottom: 2rem;
    }
    .summary-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #FF0000;
    }
    .error-box {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #f44336;
    }
    .success-box {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">📺 YouTube Video Summarizer</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv('OPENAI_API_KEY', ''),
            help="Enter your OpenAI API key. You can get one from https://platform.openai.com/api-keys"
        )
        
        # Summary type selection
        summary_type = st.selectbox(
            "Summary Type",
            options=["comprehensive", "brief", "bullet_points"],
            index=0,
            help="Choose the type of summary you want"
        )
        
        # Language preferences
        st.subheader("Language Preferences")
        languages = st.multiselect(
            "Preferred Languages",
            options=["en", "en-US", "en-GB", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh"],
            default=["en", "en-US", "en-GB"],
            help="Select preferred languages for transcript (in order of preference)"
        )
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This tool extracts transcripts from YouTube videos and generates AI-powered summaries using OpenAI's GPT models.
        
        **Features:**
        - Multiple summary types
        - Language preference support
        - Handles long videos by chunking
        - Error handling for videos without transcripts
        """)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🎬 Video Input")
        
        # URL input
        youtube_url = st.text_input(
            "YouTube URL",
            placeholder="https://www.youtube.com/watch?v=...",
            help="Paste any YouTube video URL here"
        )
        
        # Example URLs
        with st.expander("📋 Example URLs"):
            st.code("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            st.code("https://youtu.be/dQw4w9WgXcQ")
            st.code("https://www.youtube.com/shorts/dQw4w9WgXcQ")
    
    with col2:
        st.header("🚀 Actions")
        
        # Summarize button
        summarize_btn = st.button(
            "📝 Generate Summary",
            type="primary",
            use_container_width=True,
            disabled=not (youtube_url and api_key)
        )
        
        if not api_key:
            st.warning("⚠️ Please enter your OpenAI API key in the sidebar")
        elif not youtube_url:
            st.info("ℹ️ Please enter a YouTube URL")
    
    # Processing and results
    if summarize_btn and youtube_url and api_key:
        try:
            # Initialize summarizer
            summarizer = YouTubeSummarizer(api_key)
            
            # Create progress indicators
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Extract video ID for display
            video_id = summarizer.extract_video_id(youtube_url)
            if video_id:
                st.markdown(f"**Video ID:** `{video_id}`")
            
            # Process video
            status_text.text("🔍 Extracting video information...")
            progress_bar.progress(20)
            
            status_text.text("📄 Fetching transcript...")
            progress_bar.progress(40)
            
            status_text.text("🤖 Generating AI summary...")
            progress_bar.progress(60)
            
            # Get summary
            result = summarizer.summarize_video(youtube_url, summary_type)
            
            progress_bar.progress(100)
            status_text.text("✅ Summary completed!")
            
            # Display results
            st.markdown("---")
            st.header("📊 Results")
            
            if result['error']:
                st.markdown(f'<div class="error-box"><strong>❌ Error:</strong> {result["error"]}</div>', 
                           unsafe_allow_html=True)
            else:
                # Success message
                st.markdown('<div class="success-box"><strong>✅ Summary generated successfully!</strong></div>', 
                           unsafe_allow_html=True)
                
                # Video information
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Video ID", result['video_id'])
                with col2:
                    st.metric("Transcript Available", "✅ Yes" if result['transcript_available'] else "❌ No")
                with col3:
                    st.metric("Summary Type", summary_type.title())
                
                # Summary
                st.subheader(f"📝 {summary_type.title()} Summary")
                st.markdown(f'<div class="summary-box">{result["summary"]}</div>', 
                           unsafe_allow_html=True)
                
                # Transcript section
                if result['transcript']:
                    with st.expander("📄 View Full Transcript"):
                        st.text_area(
                            "Transcript",
                            value=result['transcript'],
                            height=300,
                            disabled=True
                        )
                
                # Download options
                st.subheader("💾 Download Options")
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download summary
                    summary_filename = f"summary_{result['video_id']}_{summary_type}.txt"
                    st.download_button(
                        label="📥 Download Summary",
                        data=result['summary'],
                        file_name=summary_filename,
                        mime="text/plain"
                    )
                
                with col2:
                    # Download transcript
                    if result['transcript']:
                        transcript_filename = f"transcript_{result['video_id']}.txt"
                        st.download_button(
                            label="📥 Download Transcript",
                            data=result['transcript'],
                            file_name=transcript_filename,
                            mime="text/plain"
                        )
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
        except Exception as e:
            st.markdown(f'<div class="error-box"><strong>❌ Unexpected Error:</strong> {str(e)}</div>', 
                       unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <p>Built with ❤️ using Streamlit and OpenAI GPT | 
        <a href="https://github.com/openai/openai-python" target="_blank">OpenAI Python</a> | 
        <a href="https://github.com/jdepoix/youtube-transcript-api" target="_blank">YouTube Transcript API</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()