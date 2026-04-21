import argparse
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    # User commandline parser
    parser = argparse.ArgumentParser(
        prog="Boot.dev AI Agent",
        description="The program takes the user's prompt and shoves it in the Gemini's infinite gullet.",
        epilog="Be advised that token cost usage may apply."
        )
    parser.add_argument(
        "user_prompt", 
        type=str, 
        help="User prompt"
        )
    parser.add_argument(
        "--verbose", 
        action="store_true", 
        help="Enable verbose output"
        )
    args = parser.parse_args()
    contents = args.user_prompt  # User prompt
    verbose = args.verbose
    # contents = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]  # User messages
    
    # Environment loader
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Gemini API Key not found.\nPlease add the following to the .env file:\nGEMINI_API_KEY='your_api_key_here'")

    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"

    for _ in range(20):
        response = client.models.generate_content(
            model=model, 
            contents=messages, 
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt  #, temperature=0
                )
            )
        
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)


        if response.function_calls:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=verbose)
                if (
                    not function_call_result.parts 
                    or not function_call_result.parts[0].function_response 
                    or not function_call_result.parts[0].function_response.response
                    ):
                    raise Exception("Error: Some parts in the response are missing.")
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                function_responses.append(function_call_result.parts[0])
        else:
            if verbose:
                print(f"User prompt: {contents}")
                show_token_metadata(response=response)
            print("Response:")
            print(response.text)
            return
     
        messages.append(types.Content(role="user", parts=function_responses))
        
    print("Error: Max interations reached without a final response", file=sys.stderr)
    sys.exit(1)


def show_token_metadata(response):
    if response is None:
        raise RuntimeError("I'm sorry, but the token metadata is empty. Please check whether the Gemini service is working.")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
