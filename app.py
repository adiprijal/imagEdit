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