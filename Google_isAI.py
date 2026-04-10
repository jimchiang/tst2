import openai
import re

# Set up your OpenAI API key
api_key = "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"
openai.api_key = api_key

# Define the sentence to analyze
sentence_to_analyze = "This is an AI-generated sentence."

# Generate similar sentences using the OpenAI API
response = openai.Completion.create(
    engine="text-davinci-002",
    prompt="Write a sentence similar to: '" + sentence_to_analyze + "'",
    max_tokens=50,
    n=5,  # Number of generated sentences
    stop=None,  # Stop generating sentences when no continuation is possible
    temperature=0.5  # Controls the randomness of the generated text
)

# Extract the generated sentences from the response
generated_sentences = [choice.text.strip() for choice in response.choices]

# Check if the given sentence matches any of the generated sentences
def is_ai_generated(sentence_to_analyze, generated_sentences):
    for generated_sentence in generated_sentences:
        # Compare the similarity between the given sentence and the generated one
        similarity = similar(sentence_to_analyze.lower(), generated_sentence.lower())
        if similarity > 0.8:  # Adjust the threshold as needed
            return True
    return False

# Calculate similarity between two sentences
def similar(a, b):
    return sum([a[i] == b[i] for i in range(min(len(a), len(b)))]) / max(len(a), len(b))

# Check if the sentence is AI-generated
if is_ai_generated(sentence_to_analyze, generated_sentences):
    print("The sentence is likely AI-generated.")
else:
    print("The sentence is not AI-generated.")