import os
import glob
import yt_dlp
from langchain_core.documents import Document

class VideoLoader:
    """
    Handles data ingestion from YouTube.
    Implements a 'Circuit Breaker' pattern: if the external API (YouTube) 
    blocks the request, it automatically fails over to a local static dataset.
    """

    def __init__(self, videoUrl):
        self.videoUrl = videoUrl
        # Path to the local file used when live connection fails
        self.fallbackFilePath = "fallback_transcript.txt"

    def downloadAndLoad(self):
        """
        Attempts to download the transcript. If blocked, loads the fallback file.
        Returns:
            list[Document]: The loaded text wrapped in a LangChain Document.
        """
        print(f"\n[Loader] Initiating connection to: {self.videoUrl}...")
        
        try:
            # Attempt live extraction
            return self._executeLiveDownload()
        except Exception as e:
            # Error Handling: Detect blocking and switch strategy
            print(f"\n[Network Error] Connection to YouTube failed/blocked.")
            print(f"Details: {e}")
            return self._activateFallbackMode()

    def _executeLiveDownload(self):
        """
        Private method to handle the yt-dlp interaction with anti-bot headers.
        """
        print("[Loader] Attempting live transcript extraction...")
        
        ydlOpts = {
            'skip_download': True,      
            'writesubtitles': True,     
            'writeautomaticsub': True,
            'subtitleslangs': ['en', 'hi'], # English and Hindi
            'outtmpl': 'temp_subs',     
            'quiet': True,
            'no_warnings': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        }

        with yt_dlp.YoutubeDL(ydlOpts) as ydl:
            ydl.download([self.videoUrl])

        # Find the downloaded file
        downloadedFiles = glob.glob("temp_subs*")
        if not downloadedFiles:
            raise Exception("No transcript data returned from YouTube.")

        # Priority Sort: Prefer English (.en.) over others
        targetFile = sorted(downloadedFiles, key=lambda x: 0 if ".en." in x else 1)[0]
        
        cleanText = self._parseVttFile(targetFile)

        # Cleanup: Remove temp files to keep directory clean
        for f in downloadedFiles:
            try: os.remove(f)
            except: pass
            
        print("[Loader] Live extraction successful.")
        return [Document(page_content=cleanText, metadata={"source": self.videoUrl, "type": "live"})]

    def _activateFallbackMode(self):
        """
        Loads the local fallback file to ensure system availability.
        """
        print("---------------------------------------------------------------")
        print(f"   ⚠️  CIRCUIT BREAKER ACTIVATED: YouTube Access Blocked")
        print(f"   Context: Switching to local fallback dataset.")
        print("---------------------------------------------------------------")
        
        if not os.path.exists(self.fallbackFilePath):
            # Create a dummy file if it's missing, preventing a crash
            print(f"[Warning] Fallback file '{self.fallbackFilePath}' not found. Creating default.")
            with open(self.fallbackFilePath, "w") as f:
                f.write("This is a generated fallback transcript. YouTube connection was blocked, so we are using this static text to demonstrate the RAG pipeline.")
        
        with open(self.fallbackFilePath, "r", encoding="utf-8") as f:
            fallbackText = f.read()
            
        print(f"[Loader] Loaded {len(fallbackText)} characters from local storage.")
        return [Document(page_content=fallbackText, metadata={"source": "Fallback File", "type": "static"})]

    def _parseVttFile(self, filePath):
        """
        Parses the VTT subtitle format to extract raw text.
        """
        extractedText = ""
        with open(filePath, "r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in lines:
                # Filter out timestamps and headers
                if "-->" in line or "WEBVTT" in line: continue
                # Remove HTML tags
                cleanLine = line.replace("&nbsp;", " ").replace("<i>", "").replace("</i>", "")
                extractedText += cleanLine.strip() + " "
        return extractedText