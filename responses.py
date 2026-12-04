import datetime
import subprocess


def respond_to_command(command):
    text = command.lower().strip()

    if any(word in text for word in ["hello", "hi jarvis", "hey jarvis"]):
        response = "Hello! How can I help you?"

    elif "how are you" in text:
        response = "I'm doing great. Thanks for asking!"

    elif "your name" in text or "who are you" in text:
        response = "I am Jarvis, your personal assistant."

    elif "time" in text:
        response = "The time is " + datetime.datetime.now().strftime("%I:%M %p")

    elif "weather" in text:
        response = "I cannot check live weather yet."

    elif "date" in text or "today" in text:
        response = "Today is " + datetime.datetime.now().strftime("%A, %B %d, %Y")

    elif any(phrase in text for phrase in [
        "working perfectly", "working fine", "working great", "you are working"
    ]):
        response = "Thank you! I'm glad I could help."

    elif any(phrase in text for phrase in [
        "listen to my voice", "can you hear me", "hear my voice"
    ]):
        response = "Yes, I can hear you clearly. Your microphone and speech recognition are working."

    elif any(phrase in text for phrase in [
        "anything you would like to say",
        "anything you would like to say to me",
        "anything to say to me",
        "anything you want to say",
        "is there anything to say",
        "say something to me"
    ]):
        response = "I would like to remind you that every great project starts with one small step. Keep learning and building!"

    elif "help" in text:
        response = "You can ask me the time, date, weather, or say hello."

    else:
        response = "Sorry, I don't know how to answer that yet."

    print("\nJarvis:", response)
    subprocess.run(["spd-say", response], check=False, timeout=20)
