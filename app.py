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

# 1. SETUP & AUTHENTICATION
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 2. SYSTEM INSTRUCTIONS (The Agent's Persona)
SYSTEM_PROMPT = """
You are an expert Image Editing Agent. Your job is to analyze the user's natural language request and determine the specific technical operation needed.
You must output a strictly valid JSON object with these fields:
- "action": One of ["remove_background", "resize", "grayscale", "no_op"].
- "width": (Integer) Only if resizing, otherwise null.
- "height": (Integer) Only if resizing, otherwise null.
- "thought_process": A brief explanation of why you chose this action.
"""

# 3. RESILIENCE LOGIC (Exponential Backoff for 429/503 Errors)
@retry(
    stop=stop_after_attempt(5), 
    wait=wait_exponential(multiplier=1, min=4, max=60), 
    retry=retry_if_exception_type(errors.ClientError)
)
def safe_generate_content(prompt):
    """Encapsulates the Gemini API call with automatic retries."""
    return client.models.generate_content(
        model='gemini-3-flash-preview',
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json"
        )
    )

# 4. UI CONFIGURATION
st.set_page_config(page_title="Gemini Lens Agent", layout="wide")
st.title("🤖 Gemini 3: Universal Image Agent")

# Sidebar for controls
st.sidebar.title("📸 Controls")
uploaded_file = st.sidebar.file_uploader("Upload an Image", type=["jpg", "png", "jpeg"])

# 5. SESSION STATE INITIALIZATION (Fixes disappearing results)
if 'result_img' not in st.session_state:
    st.session_state.result_img = None
if 'last_thought' not in st.session_state:
    st.session_state.last_thought = ""

# 6. MAIN APPLICATION LOGIC
if uploaded_file:
    col1, col2 = st.columns(2)
    input_image = Image.open(uploaded_file)
    
    with col1:
        st.subheader("Original Image")
        st.image(input_image, use_container_width=True)
    
    prompt = st.text_input("What should the agent do?", placeholder="e.g., Remove the background for a sticker")
    
    if st.button("Execute Agent") and prompt:
        with st.spinner("Gemini is thinking..."):
            try:
                # API Call with Retry Logic
                response = safe_generate_content(prompt)
                data = json.loads(response.text)

                # If Gemini returns a list, take the first item
                if isinstance(data, list):
                    plan = data[0]
                else:
                    plan = data
                
                # Store thought in state
                st.session_state.last_thought = plan.get('thought_process', 'No thought provided.')
                
                # Execute the tool
                img_bytes = uploaded_file.getvalue()
                result = process_image(
                    img_bytes, 
                    plan['action'], 
                    plan.get('width'), 
                    plan.get('height')
                )
                
                # Save result to Session State
                if result:
                    if isinstance(result, bytes):
                        st.session_state.result_img = Image.open(io.BytesIO(result))
                    else:
                        st.session_state.result_img = result
                
            except Exception as e:
                st.error(f"Execution failed: {e}")

    # 7. PERSISTENT RESULT DISPLAY
    if st.session_state.result_img:
        with col2:
            st.subheader("Agent Result")
            st.image(st.session_state.result_img, use_container_width=True)
            
            # Show the thought process consistently
            if st.session_state.last_thought:
                st.info(f"🧠 **Agent Thought:** {st.session_state.last_thought}")
            
            # Download Logic
            buf = io.BytesIO()
            st.session_state.result_img.save(buf, format="PNG")
            st.download_button(
                label="📥 Download Edited Image",
                data=buf.getvalue(),
                file_name="edited_by_gemini.png",
                mime="image/png"
            )

else:
    st.info("👈 Please upload an image in the sidebar to begin.")