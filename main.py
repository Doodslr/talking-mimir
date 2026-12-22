def main():
    print("Loading Mimir's voice...", flush=True)
    from cbvoice import speak

    greeting = "Greetings, what's your name?"
    print(greeting, flush=True)
    speak(greeting)
    # This prompt uses the keyboard. The microphone starts after the greeting.
    name = input("Type your name and press Enter: ").strip() or "brother"

    prompt = f"Aye, {name}. What knowledge do you seek?"
    print(prompt, flush=True)
    speak(prompt)

    print("Loading speech recognition...", flush=True)
    from recognition import listen
    from brain import ask_mimir

    while True:
        # Only record once per turn, so the first question reaches Ollama.
        question = listen().strip()
        if not question:
            print("No speech detected. Try again.")
            continue

        print(f"You: {question}", flush=True)
        if question.lower().rstrip(" .!?") == "end":
            speak("Farewell, brother.")
            break

        print("Waiting for Ollama...", flush=True)
        answer = ask_mimir(question)
        if not answer or not answer.strip():
            print("Ollama returned an empty answer. Try again.")
            continue

        print(f"Mimir: {answer}", flush=True)
        speak(answer)


if __name__ == "__main__":
    main()
