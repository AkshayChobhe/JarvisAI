from AppOpener import close, open as appopen # to open and close apps
from webbrowser import open as webopen # web browser functionality
from pywhatkit import search, playonyt # for google search annd youtube playback
from dotenv import dotenv_values # manage env
from bs4 import BeautifulSoup # for parsing HTML content
from rich import print # for styled console output
from groq import Groq # for AI chat functionalities
import webbrowser # opening URLs
import subprocess # for interacting with the system
import requests # for making HTTP requests
import keyboard # for keyboard related actions
import asyncio # for asynchronous programming
import os # for os functionalities
import urllib.parse # for decoding URL-encoded characters

# Load env variables
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

# Define CSS classes for parsing specific elements in HTML content
classes = ["zCubwf","hgKElc","LTKOO sY7ric","Z0LcW","gsrt vk_bk FzvWSb YwPhnf","pclqee","tw-Data-text tw-text-small tw-ta","IZ6rdc",
            "O5uR6d LTKOO","vlzY6d","webanswers-webanswers_table__webanswers-table","dDoNo ikb4Bb gsrt","sXLaOe","LWkfKe","VQF4g",
            "qv3Wpe","kno-rdesc","SPZz6b"]

# Define a user-agent for making web-requests
useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.7204.50 Safari/537.36"

# Initialize the Groq client using the provided API key.
client = Groq(api_key=GroqAPIKey)

# Predefined professional responses for user interactions
professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.",
    "I'm at your service for any additional questions or support you may need--don't hesitate to ask.",
]

# List to store chat messages
messages = []

# System message to provide context to the chatbot
# SystemChatBot = [{"role":"system", "content":f"Hello, I am {os.environ['Username']}, You're a IT engineer. You have to develop something."}]
SystemChatBot = [{"role":"system", "content":"You are a content writer AI that writes engaging, human-like articles and avoids providing step-by-step coding instructions unless explicitly asked."}] # chatgpt

# Function to perform google search
def GoogleSearch(Topic):
    search(Topic) # pywhatkit's search fucntion to perform google search
    return True

# Function to generate content using AI and save to a file
def Content(Topic):
    # Nested function to open a file in notepad
    def OpenNotepad(File):
        default_text_editor = 'notepad.exe' # default text editor
        subprocess.Popen([default_text_editor, File]) # open file in notepad
    
    # Nested function to generate content using AI
    def ContentWriterAI(prompt):
        messages.append({"role":"user","content":f"{prompt}"}) # add user's prompt to messages

        completion = client.chat.completions.create(
            model = "mistral-saba-24b", #specify AI model
            messages = SystemChatBot + messages, # include system instructions and chat history
            max_tokens = 2048, # Limit max tokens in response
            temperature = 0.7, # adjust response randomness
            top_p = 1, # use nucleus sampling for response diversity
            stream = True, # Enable streaming response
            stop = None # Allow the model to determine stopping conditions.
        )

        Answer = "" # initialise empty string for response

        # Process streamed response chunks
        for chunk in completion:
            if chunk.choices[0].delta.content: # check for content in current chunk
                Answer += chunk.choices[0].delta.content # append the content to answer

        Answer = Answer.replace("</s>","") # remove unwanted tokens from response
        messages.append({"role":"assistant","content": Answer}) # Add AI's response to messages
        return Answer
    
    Topic: str = Topic.replace("Content ","") # remove "Content " from topic
    UserPrompt = f"Write an engaging, article-style explanation about {Topic}. Do not provide code or technical steps. Keep it informative and easy to understand." # construct user prompt chatgpt
    ContentByAI = ContentWriterAI(Topic) # generate content using AI

    # save the generated content to a text file
    with open(rf"Data\{Topic.lower().replace(' ','')}.txt","w", encoding= "utf-8") as file:
        file.write(ContentByAI) # write content to file
        file.close()

    OpenNotepad(rf"Data\{Topic.lower().replace(' ','')}.txt") # open file in notepad
    return True # indicate success

# Function to seach a topic on youtube
def YoutubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}" # construct youtube search url
    webbrowser.open(Url4Search) # open url
    return True

# Function to play video on youtube
def PlayYoutube(query):
    playonyt(query) # use pywhatkit's playonyt function to play video
    return True

# Function to open an app or a relevant webpage
def OpenApp(app, sess = requests.session()):

    try:
        appopen(app, match_closet=True, output=True, throw_error=True) # Attempt to open app
        return True

    except:
        # Nested function to extract links from HTML content
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser') # parse the HTML content
            links = soup.find_all('a',{'jsname':'UWckNb'}) # Find relevant links
            return [link.get('href') for link in links] # return the links
            # links = []

            # for a_tag in soup.find_all('a', href=True):
            #     href = a_tag['href']
            #     if href.startswith('/url?q='):
            #         # Extract the real URL part
            #         url = href.split('/url?q=')[1].split('&')[0]
            #         url = urllib.parse.unquote(url)  # decode URL-encoded characters
            #         links.append(url)
            # return links

        # Nested function to perform a google search and retrieve HTML
        def search_google(query):
            url = f"https://www.google.com/search?q={query}" # construct google seach URL
            headers = {"User-Agent": useragent} # use the pre-defined useragent
            response = sess.get(url, headers=headers) # perform the get request

            if response.status_code == 200:
                return response.text # return the HTML content
            else:
                print("Failed to retrieve search results.") # print an error message
            return None

        html = search_google(app) # perform google search

        if html:
            # links = extract_links(html)[0] # extract first link from search results
            links = extract_links(html)
            if links:
                link = links[0]
                webopen(link)
            else:
                print(f"No links found in search results for {app}.")
            # webopen(link) # open link in web browser

        return True

# Function to close app
def CloseApp(app):
    if "chrome" in app:
        pass # skip if app is chrome 
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True) # attempt to close app
            return True
        
        except:
            return False

# Function to execute system-level commands
def System(command):
    # mute system volume
    def mute():
        keyboard.press_and_release("volume mute") # simulate mute key press
    
    # unmute system volume
    def unmute():
        keyboard.press_and_release("volume mute") # simulate unmute key press

    # increase system volume
    def volume_up():
        keyboard.press_and_release("volume up") # simulate volume up key press

    # decrease system volume
    def volume_down():
        keyboard.press_and_release("volume down") # simulate volume down key press

    # Execute the appropriate commands
    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()
    
    return True

# Helper function
async def run_concurrently_with_delays(funcs, delay_between=0.5):
    tasks = []
    for func in funcs:
        task = asyncio.create_task(func)
        tasks.append(task)
        await asyncio.sleep(delay_between)  # Delay between launching each task
    results = await asyncio.gather(*tasks)
    # print(results)
    return results

# Asynchronous function to trnaslate and excute user commands
async def TranslateAndExecute(commands: list[str]):

    funcs = [] # list to save async. tasks

    for command in commands:

        if command.startswith("open"):

            if "open it" in command or "open file" in command: # igonre open it commands
                continue
            fun = asyncio.to_thread(OpenApp, command.removeprefix("open ")) # schedule app opening
            funcs.append(fun)

        elif command.startswith("general "): # placeholder for general commands
            pass

        elif command.startswith("realtime "): # placeholder for real-time commands
            pass

        elif command.startswith("close "): # Handle close commands
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close ")) # schedule app closing
            funcs.append(fun)

        elif command.startswith("play "): # Handle play commands
            fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play ")) # schedule youtube playback
            funcs.append(fun)

        elif command.startswith("content "): # Handle content commands
            fun = asyncio.to_thread(Content, command.removeprefix("content ")) # schedule content creation
            funcs.append(fun)

        elif command.startswith("google search "): # Handle google search commands
            fun = asyncio.to_thread(GoogleSearch, command.removeprefix("google search ")) # schedule google search
            funcs.append(fun)

        elif command.startswith("youtube search "): # Handle youtube search commands
            fun = asyncio.to_thread(YoutubeSearch, command.removeprefix("youtube search ")) # schedule youtube search
            funcs.append(fun)
        
        elif command.startswith("system "): # Handle system commands
            fun = asyncio.to_thread(System, command.removeprefix("system ")) # schedule system command
            funcs.append(fun)

        else:
            print(f"No Function Found. For {command}") # print error for unrecongized commands
    
    # results = await asyncio.gather(*funcs) # execute all tasks concurrently.
    results = await run_concurrently_with_delays(funcs)

    for result in results: # process the results
        if isinstance(result, str):
            yield result
        else:
            yield result

# Asynchronous function to automate command execution
async def Automation(commands: list[str]):

    async for result in TranslateAndExecute(commands): # Translate and execute commands
        pass

    return True

if __name__ == "__main__":
    asyncio.run(Automation(["open instagram","open facebook","open whatsapp","open telegram"]))