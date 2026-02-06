"""Streamlit UI for a small image-editing agent backed by Gemini."""

import streamlit as st
import os
import io
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from PIL import Image
from image_utils import process_image
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# Load secrets from .env so local dev is easy.
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """
You are an expert Image Editing Agent. Your job is to analyze the user's natural language request and determine the specific technical operation needed.
You must output a strictly valid JSON object with these fields:
- "action": One of ["remove_background", "resize", "grayscale", "no_op"].
- "width": (Integer) Only if resizing, otherwise null.
- "height": (Integer) Only if resizing, otherwise null.
- "thought_process": A brief explanation of why you chose this action.
"""

@retry(
    stop=stop_after_attempt(5),  
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type(errors.ClientError)
)
def safe_generate_content(prompt):
    # Call Gemini and auto-retry if rate-limited or temporarily unavailable.
    return client.models.generate_content(
        model='gemini-3-flash-preview',
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json"
        )
    )

st.set_page_config(page_title="Gemini Lens Agent", layout="wide")
st.title("🤖 Gemini 3: Universal Image Agent")
st.sidebar.title("📸 Gemini Lens Agent")

uploaded_file = st.sidebar.file_uploader("Upload an Image", type=["jpg", "png", "jpeg"])

if uploaded_file:
    input_image = Image.open(uploaded_file)
    st.image(input_image, caption="Original Image", width=400)
    
    prompt = st.text_input("How should I edit this?", placeholder="e.g., Remove the background")
    
    if st.button("Execute Agent") and prompt:
        with st.spinner("Gemini is planning (will retry automatically if rate limited)..."):
            try:
                response = safe_generate_content(prompt)
                # Convert the model response into a plan the app can execute.
                plan = json.loads(response.text)
                st.info(f"🧠 **Agent Thought:** {plan.get('thought_process')}")
                
                img_bytes = uploaded_file.getvalue()
                
                if plan['action'] == "no_op":
                    st.warning("I wasn't sure what to do with that request.")
                else:
                    # Run the requested image transformation.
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
                    
                    buf = io.BytesIO()
                    result_img.save(buf, format="PNG")
                    st.download_button("Download Image", buf.getvalue(), file_name="edited_gemini.png")

            except Exception as e:
                st.error(f"Final Error after retries: {e}")

else:
    st.info("👈 Upload an image in the sidebar to get started!")