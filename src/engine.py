import sys
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings
from langchain_ollama import ChatOllama
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

class AiEngine:
    """
    Core AI logic controller.
    Responsible for:
    1. Vectorizing text (converting text to math).
    2. Managing the retrieval chain (finding relevant answers).
    """

    def __init__(self):
        # We use a lightweight model for embeddings to ensure speed
        self.embedModelName = "nomic-embed-text"
        # We use a more capable model for reasoning and generating answers
        self.chatModelName = "llama3" 
        
        self.vectorStore = None
        self.conversationChain = None

    def ingest(self, documentList):
        """
        Takes raw documents, splits them into chunks, and indexes them into the Vector Database.
        """
        print(f"[Engine] Vectorizing content using {self.embedModelName}...")
        
        # Split text into manageable chunks (1000 chars is a good balance for context)
        textSplitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        documentChunks = textSplitter.split_documents(documentList)
        
        print(f"[Engine] Processing {len(documentChunks)} text chunks...")

        try:
            # Create embeddings (This effectively 'learns' the content of the video)
            embeddings = OllamaEmbeddings(model=self.embedModelName)
            self.vectorStore = FAISS.from_documents(documentChunks, embeddings)
            print("[Engine] Knowledge Base built successfully.")
        except Exception as e:
            print(f"\n[Engine Error] Could not connect to Ollama: {e}")
            print("Tip: Ensure you ran 'ollama pull nomic-embed-text'!")
            sys.exit(1)

    def ask(self, queryText):
        """
        Processes a user query against the indexed knowledge base.
        """
        if not self.conversationChain:
            self._initializeChain()
        
        # Invoke the RAG pipeline
        response = self.conversationChain.invoke({"input": queryText})
        return response["answer"]

    def _initializeChain(self):
        """
        Internal method to set up the Prompt Template and Retrieval Chain.
        """
        llm = ChatOllama(model=self.chatModelName)
        
        # Define strict behavior for the AI to avoid hallucinations
        prompt = ChatPromptTemplate.from_template("""
            Answer the question based ONLY on the context below. 
            If the answer is not in the context, say "I don't see that mentioned in the video."
            
            Context:
            {context}
            
            Question: {input}
        """)
        
        documentChain = create_stuff_documents_chain(llm, prompt)
        retriever = self.vectorStore.as_retriever()
        
        self.conversationChain = create_retrieval_chain(retriever, documentChain)