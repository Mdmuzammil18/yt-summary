import os
import re
from typing import Optional, Dict, Any
import requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
import openai
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class YouTubeSummarizer:
    def __init__(self, openai_api_key: str):
        """
        Initialize the YouTube Summarizer with OpenAI API key.
        
        Args:
            openai_api_key (str): Your OpenAI API key
        """
        openai.api_key = openai_api_key
        self.client = openai.OpenAI(api_key=openai_api_key)
    
    def extract_video_id(self, youtube_url: str) -> Optional[str]:
        """
        Extract video ID from various YouTube URL formats.
        
        Args:
            youtube_url (str): YouTube video URL
            
        Returns:
            Optional[str]: Video ID if found, None otherwise
        """
        # Handle different YouTube URL formats
        patterns = [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([^&\n?#]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/embed/([^&\n?#]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/v/([^&\n?#]+)',
            r'(?:https?://)?youtu\.be/([^&\n?#]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, youtube_url)
            if match:
                return match.group(1)
        
        return None
    
    def get_video_info(self, video_id: str) -> Dict[str, Any]:
        """
        Get basic video information using YouTube Data API v3.
        Note: This is a simplified version. For production, you'd want to use the official API.
        
        Args:
            video_id (str): YouTube video ID
            
        Returns:
            Dict[str, Any]: Video information
        """
        # This is a placeholder - in a real implementation, you'd use YouTube Data API
        # For now, we'll return basic info structure
        return {
            'title': f'Video {video_id}',
            'duration': 'Unknown',
            'views': 'Unknown',
            'upload_date': 'Unknown'
        }
    
    def get_transcript(self, video_id: str, languages: list = ['en', 'en-US', 'en-GB']) -> Optional[str]:
        """
        Get transcript from YouTube video.
        
        Args:
            video_id (str): YouTube video ID
            languages (list): Preferred languages for transcript
            
        Returns:
            Optional[str]: Video transcript text or None if not available
        """
        try:
            # Create API instance
            api = YouTubeTranscriptApi()
            
            # Get list of available transcripts
            transcript_list = api.list(video_id)
            
            # Try to find transcript in preferred languages
            try:
                transcript = transcript_list.find_transcript(languages)
            except:
                # If preferred languages not found, try manually created transcripts
                try:
                    transcript = transcript_list.find_manually_created_transcript(languages)
                except:
                    # Fall back to auto-generated transcripts
                    try:
                        transcript = transcript_list.find_generated_transcript(languages)
                    except:
                        # Use any available transcript
                        transcript = next(iter(transcript_list))
            
            # Fetch the transcript data
            transcript_data = transcript.fetch()
            
            # Convert transcript data to text using attribute access
            transcript_text = ' '.join([entry.text for entry in transcript_data])
            return transcript_text
            
        except Exception as e:
            print(f"Error getting transcript: {str(e)}")
            return None
            
        except Exception as e:
            print(f"Error getting transcript: {str(e)}")
            return None
    
    def chunk_text(self, text: str, max_tokens: int = 3000) -> list:
        """
        Split text into chunks that fit within token limits.
        
        Args:
            text (str): Text to chunk
            max_tokens (int): Maximum tokens per chunk
            
        Returns:
            list: List of text chunks
        """
        # Rough estimation: 1 token ≈ 4 characters
        max_chars = max_tokens * 4
        
        if len(text) <= max_chars:
            return [text]
        
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            if current_length + word_length > max_chars and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = word_length
            else:
                current_chunk.append(word)
                current_length += word_length
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def summarize_text(self, text: str, summary_type: str = "comprehensive") -> str:
        """
        Generate summary using OpenAI GPT.
        
        Args:
            text (str): Text to summarize
            summary_type (str): Type of summary ("brief", "comprehensive", "bullet_points")
            
        Returns:
            str: Generated summary
        """
        # Define prompts for different summary types
        prompts = {
            "brief": "Provide a brief 2-3 sentence summary of the following video transcript:",
            "comprehensive": "Provide a comprehensive summary of the following video transcript, including main points, key insights, and important details:",
            "bullet_points": "Summarize the following video transcript in bullet points, highlighting the main topics and key information:"
        }
        
        prompt = prompts.get(summary_type, prompts["comprehensive"])
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant that creates clear, accurate summaries of video content."},
                    {"role": "user", "content": f"{prompt}\n\n{text}"}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def summarize_long_transcript(self, transcript: str, summary_type: str = "comprehensive") -> str:
        """
        Summarize long transcripts by chunking and then creating a final summary.
        
        Args:
            transcript (str): Full transcript text
            summary_type (str): Type of summary
            
        Returns:
            str: Generated summary
        """
        chunks = self.chunk_text(transcript)
        
        if len(chunks) == 1:
            return self.summarize_text(chunks[0], summary_type)
        
        # Summarize each chunk
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            print(f"Summarizing chunk {i+1}/{len(chunks)}...")
            chunk_summary = self.summarize_text(chunk, "comprehensive")
            chunk_summaries.append(chunk_summary)
        
        # Combine chunk summaries
        combined_summary = "\n\n".join(chunk_summaries)
        
        # Generate final summary
        final_prompt = f"Create a final {summary_type} summary from these section summaries of a video transcript:"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant that creates clear, accurate summaries of video content."},
                    {"role": "user", "content": f"{final_prompt}\n\n{combined_summary}"}
                ],
                max_tokens=1200,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating final summary: {str(e)}"
    
    def summarize_video(self, youtube_url: str, summary_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Complete pipeline to summarize a YouTube video.
        
        Args:
            youtube_url (str): YouTube video URL
            summary_type (str): Type of summary ("brief", "comprehensive", "bullet_points")
            
        Returns:
            Dict[str, Any]: Summary results and metadata
        """
        result = {
            'url': youtube_url,
            'video_id': None,
            'title': None,
            'transcript_available': False,
            'transcript': None,
            'summary': None,
            'error': None
        }
        
        try:
            # Extract video ID
            video_id = self.extract_video_id(youtube_url)
            if not video_id:
                result['error'] = "Could not extract video ID from URL"
                return result
            
            result['video_id'] = video_id
            
            # Get video info
            video_info = self.get_video_info(video_id)
            result['title'] = video_info.get('title', 'Unknown Title')
            
            # Get transcript
            print("Fetching transcript...")
            transcript = self.get_transcript(video_id)
            
            if not transcript:
                result['error'] = "Could not retrieve transcript. Video may not have captions available."
                return result
            
            result['transcript_available'] = True
            result['transcript'] = transcript
            
            # Generate summary
            print("Generating summary...")
            summary = self.summarize_long_transcript(transcript, summary_type)
            result['summary'] = summary
            
            print("Summary completed successfully!")
            
        except Exception as e:
            result['error'] = f"Unexpected error: {str(e)}"
        
        return result


def main():
    """
    Example usage of the YouTube Summarizer.
    """
    # Load API key from .env file
    API_KEY = os.getenv('OPENAI_API_KEY')
    
    if not API_KEY:
        print("Error: OPENAI_API_KEY not found!")
        print("Please create a .env file with your OpenAI API key:")
        print("1. Create a file named '.env' in the same directory as this script")
        print("2. Add this line to the .env file: OPENAI_API_KEY=your_actual_api_key_here")
        print("3. Get your API key from: https://platform.openai.com/api-keys")
        return
    
    summarizer = YouTubeSummarizer(API_KEY)
    
    # Example usage
    youtube_url = input("Enter YouTube URL: ")
    summary_type = input("Summary type (brief/comprehensive/bullet_points) [comprehensive]: ").strip()
    
    if not summary_type:
        summary_type = "comprehensive"
    
    print(f"\nProcessing video: {youtube_url}")
    print("This may take a moment...")
    
    result = summarizer.summarize_video(youtube_url, summary_type)
    
    print("\n" + "="*50)
    print("SUMMARY RESULTS")
    print("="*50)
    
    if result['error']:
        print(f"Error: {result['error']}")
    else:
        print(f"Video ID: {result['video_id']}")
        print(f"Title: {result['title']}")
        print(f"Transcript Available: {result['transcript_available']}")
        print(f"\nSummary ({summary_type}):")
        print("-" * 30)
        print(result['summary'])
        
        # Optionally show transcript
        show_transcript = input(f"\nShow full transcript? (y/n): ").lower().startswith('y')
        if show_transcript and result['transcript']:
            print(f"\nFull Transcript:")
            print("-" * 30)
            print(result['transcript'][:2000] + "..." if len(result['transcript']) > 2000 else result['transcript'])


if __name__ == "__main__":
    main()