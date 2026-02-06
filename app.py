import streamlit as st
import os
import io
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from image_utils import process_image  


st.set_page_config(page_title="Gemini Lens Agent", layout="wide")
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """
You are an expert Image Editing Agent. Your job is to analyze the user's natural language request and determine the specific technical operation needed.

You must output a strictly valid JSON object with these fields:
- "action": One of ["remove_background", "resize", "grayscale", "no_op"].
- "width": (Integer) Only if resizing, otherwise null.
- "height": (Integer) Only if resizing, otherwise null.
- "thought_process": A brief explanation of why you chose this action.

Example User Request: "Make this photo a square 500x500 for my profile."
Example JSON Output: {"action": "resize", "width": 500, "height": 500, "thought_process": "User requested specific dimensions for a profile picture."}
"""

st.sidebar.title("📸 Gemini Lens Agent")
uploaded_file = st.sidebar.file_uploader("Upload an Image", type=["jpg", "png", "jpeg"])

st.title("Build What's Next: AI Image Agent")
st.markdown("Use **Gemini 3's reasoning** to edit images with natural language.")

if uploaded_file:
    input_image = Image.open(uploaded_file)
    st.image(input_image, caption="Original Image", width=400)
    
    prompt = st.text_input("How should I edit this?", placeholder="e.g., Remove the background for a sticker")
    
    if st.button("Execute Agent") and prompt:
        with st.spinner("Gemini is planning the edit..."):
            
            response = client.models.generate_content(
                model='gemini-2.0-flash', 
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    response_mime_type="application/json" 
                )
            )
            
            try:
                plan = json.loads(response.text)
                
                st.info(f"🧠 **Agent Thought:** {plan.get('thought_process')}")
                
                img_bytes = uploaded_file.getvalue()
                
                if plan['action'] == "no_op":
                    st.warning("I wasn't sure what edit to perform.")
                    
                else:
                    result_img = process_image(
                        img_bytes, 
                        plan['action'], 
                        plan.get('width'), 
                        plan.get('height')
                    )
                    
                    if isinstance(result_img, bytes):
                        result_img = Image.open(io.BytesIO(result_img))
                    
                    st.success(f"Action Complete: {plan['action']}")
                    st.image(result_img, caption="Edited Result")
                    
                    # Download Button
                    buf = io.BytesIO()
                    result_img.save(buf, format="PNG")
                    st.download_button("Download Image", buf.getvalue(), file_name="edited_gemini.png")

            except json.JSONDecodeError:
                st.error("The Agent failed to produce a valid plan. Please try again.")
            except Exception as e:
                st.error(f"An error occurred: {e}")

else:
    st.info("👈 Upload an image in the sidebar to get started!")