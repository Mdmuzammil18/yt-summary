# YouTube Video Summarizer

A Streamlit web application that automatically generates AI-powered summaries of YouTube videos using OpenAI's GPT models.

## Features

- 🎬 **Easy Video Input**: Simply paste any YouTube URL
- 📝 **Multiple Summary Types**: Choose from brief, comprehensive, or bullet-point summaries
- 🌍 **Language Support**: Supports multiple languages for transcript extraction
- 📊 **Progress Tracking**: Real-time progress indicators during processing
- 💾 **Download Options**: Download both summaries and transcripts
- 🎨 **Clean UI**: Modern, responsive Streamlit interface

## Installation

1. **Clone or download the repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key**:
   - Get your API key from [OpenAI Platform](https://platform.openai.com/api-keys)
   - Create a `.env` file in the project directory:
     ```
     OPENAI_API_KEY=your_actual_api_key_here
     ```
   - Or enter it directly in the web interface

## Usage

1. **Start the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

2. **Open your browser** and go to `http://localhost:8501`

3. **Configure settings** in the sidebar:
   - Enter your OpenAI API key (if not in .env file)
   - Choose summary type
   - Select preferred languages

4. **Enter a YouTube URL** and click "Generate Summary"

5. **View and download** your results!

## Supported URL Formats

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/shorts/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`

## Summary Types

- **Brief**: 2-3 sentence overview
- **Comprehensive**: Detailed summary with key insights
- **Bullet Points**: Structured highlights of main topics

## Requirements

- Python 3.7+
- OpenAI API key
- Internet connection
- Videos must have available transcripts/captions

## Troubleshooting

- **"Could not retrieve transcript"**: The video may not have captions available
- **API errors**: Check your OpenAI API key and account credits
- **Long processing times**: Large videos take longer to process due to transcript length

## License

This project is open source and available under the MIT License.