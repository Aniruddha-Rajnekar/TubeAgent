import sys
import os

# --- CRITICAL FIX: Explicitly add the current folder to Python's path ---
# This ensures Python can find the 'src' folder no matter how you run the script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Now we can import from our src package safely
from src.loader import VideoLoader
from src.engine import AiEngine

class TubeAgentApp:
    """
    Main application controller.
    Follows the Facade pattern: providing a simple interface to complex underlying logic.
    """

    def run(self):
        print("=========================================")
        print("   TubeAgent - Modular RAG System")
        print("=========================================")
        
        # 1. Input Phase
        videoUrl = input("Paste YouTube URL: ").strip()
        if not videoUrl:
            print("Error: URL cannot be empty.")
            return

        # 2. Ingestion Phase (Using the Loader Module)
        loader = VideoLoader(videoUrl)
        documents = loader.downloadAndLoad()
        
        if not documents:
            print("Exiting due to load failure.")
            return

        # 3. Processing Phase (Using the Engine Module)
        # Note: We initialize the engine only after we have data
        engine = AiEngine()
        engine.ingest(documents)
        
        # 4. Interaction Phase (User Loop)
        print("\n--- Interaction Mode (Type 'exit' to quit) ---")
        while True:
            userQuery = input("\nYour Question: ")
            
            if userQuery.lower() == "exit":
                print("Goodbye!")
                break
            
            print("Thinking...")
            try:
                answer = engine.ask(userQuery)
                print(f">> {answer}")
            except Exception as e:
                print(f"An error occurred during chat: {e}")

if __name__ == "__main__":
    app = TubeAgentApp()
    app.run()