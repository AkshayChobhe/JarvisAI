from googlesearch import search # Import the Google Search API.
from groq import Groq # Import the groq library to use its API.
from json import load,dump # Importing the function to read and write JSON files.
import datetime # Importing the datetime module for real-time date and time information.
from dotenv import dotenv_values # Import dotenv to load environment variables from .env file.

# Load environment variables from .env file.
env_vars = dotenv_values(".env")

# Retrieve specific environment variables for username, assistant name, and API key.
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

# Initialize the Groq client using the provided API key.
client = Groq(api_key=GroqAPIKey)

# Define a system instruction for the chatbot.
System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.***
*** Just answer the question from the provided data in a professional way. ***"""

# Attempt to load the chat log from a JSON file.
try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f) # Load existing chat messages from the chat log.
except:
    # If the file doesn't exist, create an empty JSON file to store chat logs.
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)

def GoogleSearch(query):
    results = list(search(query, advanced=True,num_results=5)) # Perform a Google search for the given query.
    Answer = f"The serarch results for '{query}' are:\n[start]\n"

    for i in results:
        Answer += f"Title: {i.title}\nDescription: {i.description}\n\n"

    Answer += "[end]"
    return Answer

# Function to clean up the answer by removing empty lines.
def AnswerModifier(Answer):
    lines = Answer.split('\n') # Split the response into lines.
    non_empty_lines = [line for line in lines if line.strip()] # Remove empty lines.
    modified_answer = '\n'.join(non_empty_lines) # Join the cleaned lines back together.
    return modified_answer

SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello, how can I help you?"}]

# Function to get real-time date and time information.
def Information():
    current_date_time = datetime.datetime.now() # Get the current date and time.
    day = current_date_time.strftime("%A") # Get the day of the week.
    date = current_date_time.strftime("%d") # Get the day of the month.
    month = current_date_time.strftime("%B") # Get the name of the month.
    year = current_date_time.strftime("%Y") # Get the year.
    hour = current_date_time.strftime("%H") # Get the hour in 12-hour format. %I for 24-hour format.
    minute = current_date_time.strftime("%M") # Get the minute.
    second = current_date_time.strftime("%S") # Get the second.

    # Format the information into a string.
    data = f"Please use this real-time information if needed,\n"
    data += f"Day: {day}\n"
    data += f"Date: {date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time: {hour} hours :{minute} minutes :{second} seconds.\n"
    return data

# Function to handle real-time search and response generation.
def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    # Load the chat log from the JSON file.
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
    messages.append({"role": "user", "content": f"{prompt}"})

    # Add Google search results to the system chatbot messages 
    SystemChatBot.append({"role": "user", "content": GoogleSearch(prompt)})

    # Generate a response using the Groq client.
    completion = client.chat.completions.create(
        model = "llama3-70b-8192", # Specify the model to use.
        messages = SystemChatBot + [{"role": "system", "content": Information()}] + messages, # Include system instructions, real-time info, and chat history.
        max_tokens = 2048, # Limit the maximum tokens in the response.
        temperature = 0.7, # Adds response randomnes (higher means more random).
        top_p = 1, # Use nuclear sampling to control diversity.
        stream = True, # Enable streaming responses.
        stop = None # Allow the model to determine when to stop.
    )

    Answer = ""

    # Concatenate response chunks from the streaming output.
    for chunk in completion:
        if chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    # Clean up the response by removing empty lines.
    Answer = Answer.strip().replace("</s>","")
    messages.append({"role": "assistant", "content": Answer})

    # Save the updated chat log backto the JSON file.
    with open(r"Data\ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    # Remove the most recent system message from the chatbot conversation.
    SystemChatBot.pop()
    return AnswerModifier(Answer=Answer)

# Main program entry point for interaction querying.
if __name__ == "__main__":
    while True:
        prompt = input("Enter your query: ") # Prompt the user for input.
        print(RealtimeSearchEngine(prompt)) # Call chatbot function and print its response.