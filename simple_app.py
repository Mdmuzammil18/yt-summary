import streamlit as st
import os
from youtube_summarizer import YouTubeSummarizer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    st.title("📺 YouTube Video Summarizer")
    st.write("A simple interface to summarize YouTube videos using AI")
    
    # Test basic functionality
    st.write("App is running successfully!")
    
    # Sidebar
    with st.sidebar:
        st.header("Settings")
        api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv('OPENAI_API_KEY', ''))
        summary_type = st.selectbox("Summary Type", ["comprehensive", "brief", "bullet_points"])
    
    # Main input
    youtube_url = st.text_input("Enter YouTube URL:")
    
    if st.button("Generate Summary"):
        if not api_key:
            st.error("Please enter your OpenAI API key")
            return
        
        if not youtube_url:
            st.error("Please enter a YouTube URL")
            return
        
        try:
            with st.spinner("Processing video..."):
                summarizer = YouTubeSummarizer(api_key)
                result = summarizer.summarize_video(youtube_url, summary_type)
                
                if result['error']:
                    st.error(f"Error: {result['error']}")
                else:
                    st.success("Summary generated successfully!")
                    st.subheader("Summary:")
                    st.write(result['summary'])
                    
                    if result['transcript']:
                        with st.expander("View Transcript"):
                            st.text_area("Transcript", result['transcript'], height=200)
        
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()