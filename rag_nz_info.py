from flask import Flask, request, jsonify
from langchain_community.document_loaders import PyPDFLoader
import os
import getpass
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import CharacterTextSplitter
from operator import itemgetter

from langchain_community.vectorstores import FAISS
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_openai import ChatOpenAI
import subprocess
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
# This line enables HTTPS in development environment, replace it with your actual certificate paths in production
ssl_context = ('cert.pem', 'key.pem')

# Set up the environment and load documents
os.environ['OPENAI_API_KEY'] = '<API_KEY>'
loader = PyPDFDirectoryLoader("nzinfo2/")
documents = loader.load()
print(os.path.exists('nzinfo2/'))


# Split documents into chunks
text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
docs = text_splitter.split_documents(documents)

# Create embeddings
embeddings = OpenAIEmbeddings()
# Create FAISS index
db = FAISS.from_documents(docs, embeddings)
print(db.index.ntotal)
# Create retriever
retriever = db.as_retriever()

# Define prompt template
template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

# Initialize OpenAI model
model = ChatOpenAI()

# Define the chain of operations
chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | model
    | StrOutputParser()
)

@app.route('/ask', methods=['POST'])
def ask_question():
    if not request.json or 'question' not in request.json:
        return jsonify({'error': 'Invalid request'}), 400

    question = request.json['question']
    result = chain.invoke(question)
    
    return jsonify({'result': result})

if __name__ == '__main__':
    app.run(host='0.0.0.0',ssl_context=ssl_context, port=4443, debug=True)

