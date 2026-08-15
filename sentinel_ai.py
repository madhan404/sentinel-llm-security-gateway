import os
from google import genai

# Initialize the client (it automatically picks up GEMINI_API_KEY from the environment)
client = genai.Client()
# AIzaSyBG2CmKTkXHt1dvx13nIpbIwaHBTXj-zcw

def sentinel_gateway(user_prompt):
    rules = {
        "madhan@gmail.com": "[email]",
        "4637832": "[dbpass]",
        "secretoken12kh": "[apikey]"
    }
    
    # Sanitize the input prompt
    for key, val in rules.items():
        user_prompt = user_prompt.replace(key, val)
        
    return user_prompt, rules

def reverse_sanitize(ai_response, rules):
    # This loops backward to put the real secrets back into the AI response text
    for key, val in rules.items():
        ai_response = ai_response.replace(val, key)
    return ai_response

# --- LIVE TEST PIPELINE ---
raw_prompt = "My email is madhan@gmail.com. Write a quick Python script that prints this email string."

# 1. Clean the prompt before it hits the internet
clean_prompt, history_vault = sentinel_gateway(raw_prompt)
print(f"🔒 Cleaned Prompt Sent to AI: {clean_prompt}\n")

# 2. Call the real Gemini model
print("🧠 Contacting Gemini API...")
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=clean_prompt,
)

raw_ai_output = response.text
print(f"🤖 Raw AI Response (Sanitized): {raw_ai_output}\n")

# 3. Unpack the secrets back to the safety of your own computer
final_usable_output = reverse_sanitize(raw_ai_output, history_vault)
print(f"🔓 Final Restored Output: {final_usable_output}")