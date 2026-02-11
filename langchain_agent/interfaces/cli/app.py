from langchain_agent.services.chat_service import send2Agent

def run_cli():
    print("Initializing Chat Agent...")
    print("Commands: /show_memories, /clean_memories, /save_memories, /read_memories")
    print("Type 'exit' to quit.")
    
    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("Goodbye!")
                break
            
            response = send2Agent(user_input)
            print(f"Agent: {response}")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_cli()
