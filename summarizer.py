from gpt4all import GPT4All

# Load a local GPT4All model (downloads on first run)
MODEL_NAME = "Llama-3.2-1B-Instruct-Q4_0.gguf"

llm = GPT4All(MODEL_NAME)

def summarize_answer(question, snippets):
    """
    Use GPT4All to generate a human-readable answer
    from retrieved snippets.
    """
    # Build the prompt
    context = "\n\n".join([f"File: {s['path']}\n{s['snippet']}" for s in snippets])
    prompt = f"""
You are a codebase documentation assistant. The user asked:
{question}

The following snippets are extracted **from their own repository**. 
Your job is to help the user **understand the purpose of the code and how files relate**, 
not to provide instructions on bypassing or exploiting anything.

Here are the most relevant code snippets:

{context}

Answer clearly, as if writing onboarding documentation for a new developer. 
Point out which files are relevant and what role they play.
"""

    # Run local inference
    with llm.chat_session():
        response = llm.generate(prompt, max_tokens=300)
    return response
