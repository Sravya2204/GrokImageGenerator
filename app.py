
import os
from pathlib import Path

import requests
import streamlit as st

from dotenv import load_dotenv
from openai import OpenAI


# ---------------------------------
# 1. Load environment variables
# ---------------------------------

env_path = Path(__file__).with_name(".env")

load_dotenv(dotenv_path=env_path, override=True)

api_key = os.getenv("XAI_API_KEY", "").strip()


# ---------------------------------
# 2. Streamlit page configuration
# ---------------------------------

st.set_page_config(
    page_title="Grok AI Image Generator",
    page_icon="🎨",
    layout="centered"
)

st.title("🎨 Grok AI Image Generator")

st.write(
    "Enter a text prompt and generate an image "
    "using Grok Imagine AI."
)

st.divider()


# ---------------------------------
# 3. Check API key
# ---------------------------------

if not api_key:
    st.error(
        "XAI_API_KEY not found. "
        "Please check your .env file."
    )
    st.stop()

# Do not display the complete API key
st.success("API key loaded from .env file.")


# ---------------------------------
# 4. Initialize Grok API client
# ---------------------------------

client = OpenAI(
    api_key=api_key,
    base_url="https://api.x.ai/v1"
)


# ---------------------------------
# 5. Get prompt from user
# ---------------------------------

prompt = st.text_area(
    "Enter your image prompt:",
    placeholder=(
        "Example: A beautiful Indian girl wearing "
        "a traditional red saree in a green garden..."
    ),
    height=120
)


# ---------------------------------
# 6. Generate image
# ---------------------------------

if st.button("✨ Generate Image", use_container_width=True):

    if not prompt.strip():

        st.warning("Please enter an image prompt.")

    else:

        try:

            with st.spinner(
                "Grok AI is generating your image..."
            ):

                # Send prompt to xAI Grok Imagine
                response = client.images.generate(
                    model="grok-imagine-image-2.0",
                    prompt=prompt
                )

                # Check API response
                if not response.data:
                    raise ValueError(
                        "The API did not return any image data."
                    )

                image_url = response.data[0].url

                if not image_url:
                    raise ValueError(
                        "No image URL received from the API."
                    )

                # Download generated image
                image_response = requests.get(
                    image_url,
                    timeout=120
                )

                image_response.raise_for_status()

                image_bytes = image_response.content

            # ---------------------------------
            # 7. Display generated image
            # ---------------------------------

            st.success("Image generated successfully!")

            st.image(
                image_bytes,
                caption="Generated using Grok Imagine AI",
                use_container_width=True
            )

            # ---------------------------------
            # 8. Download image
            # ---------------------------------

            st.download_button(
                label="⬇️ Download Image",
                data=image_bytes,
                file_name="grok_generated_image.png",
                mime="image/png",
                use_container_width=True
            )

        except Exception as e:

            st.error("Image generation failed!")

            st.write("Error type:", type(e).__name__)
            st.write("Error details:", str(e))

            # Display actual API error
            if getattr(e, "response", None) is not None:

                st.write(
                    "HTTP Status:",
                    e.response.status_code
                )

                st.subheader("API Error Response")
                st.code(e.response.text)

            elif getattr(e, "body", None) is not None:

                st.subheader("API Error Details")
                st.code(str(e.body))


# ---------------------------------
# 9. Footer
# ---------------------------------

st.divider()

st.caption(
    "Powered by xAI Grok Imagine API | "
    "Text-to-Image Generation"
)
