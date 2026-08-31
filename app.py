import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image
from io import BytesIO

# Set page config for a premium wide layout
st.set_page_config(
    page_title="Object Contour & Area Analyzer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background-color: #fafafa;
    }
    
    /* Title styling */
    .title-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .title-container h1 {
        margin: 0;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        font-size: 2.5rem;
    }
    
    .title-container p {
        margin: 5px 0 0 0;
        opacity: 0.9;
        font-size: 1.1rem;
    }

    /* Card styling for results */
    .metric-card {
        background-color: white;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        border: 1px solid #eaeaea;
        text-align: center;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1e3c72;
        margin: 5px 0;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

# Application Header Banner
st.markdown("""
<div class="title-container">
    <h1> Object Contour & Area Analyzer</h1>
    <p>Upload an image to segment objects, visualize contours, and compute area metrics instantly.</p>
</div>
""", unsafe_allow_html=True)

# Sidebar layout for controls and image upload
st.sidebar.header("Control Panel")

uploaded_file = st.sidebar.file_uploader(
    "Choose an image...", 
    type=["jpg", "jpeg", "png"]
)

# Advanced options in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("Processing Settings")

# Threshold Type Selection
threshold_method = st.sidebar.radio(
    "Thresholding Method",
    ["Otsu (Automatic)", "Manual Threshold"],
    index=0
)

# Manual threshold value slider (enabled only if Manual Threshold is selected)
manual_thresh_val = 127
if threshold_method == "Manual Threshold":
    manual_thresh_val = st.sidebar.slider(
        "Threshold Value",
        min_value=0,
        max_value=255,
        value=127,
        help="Pixels darker than this will be processed as foreground."
    )

# Filters
st.sidebar.markdown("---")
st.sidebar.subheader("Filter Options")

min_area = st.sidebar.slider(
    "Minimum Area Filter (px²)",
    min_value=0,
    max_value=5000,
    value=50,
    step=10,
    help="Filter out noise or smaller particles."
)

max_area = st.sidebar.slider(
    "Maximum Area Filter (px²)",
    min_value=100,
    max_value=500000,
    value=100000,
    step=100,
    help="Filter out extremely large shapes or background elements."
)

def process_image(img_array, thresh_method, manual_val, min_a, max_a):
    # Ensure it's a 3-channel RGB image for consistent processing and display
    if len(img_array.shape) == 2:
        img_rgb = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
    elif img_array.shape[2] == 4:
        img_rgb = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)
    else:
        img_rgb = img_array.copy()

    # Convert to grayscale
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    # Apply threshold based on selected method
    if thresh_method == "Otsu (Automatic)":
        ret, thresh = cv2.threshold(
            gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )
    else:
        ret, thresh = cv2.threshold(
            gray, manual_val, 255, cv2.THRESH_BINARY_INV
        )

    # Find contours
    contours, hierarchy = cv2.findContours(
        thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    result_img = img_rgb.copy()
    objects_data = []
    object_count = 0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # Apply area filters
        if min_a <= area <= max_a:
            object_count += 1
            x, y, w, h = cv2.boundingRect(cnt)
            
            # Draw bounding box (Green)
            cv2.rectangle(result_img, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Put label (Red text as in original, but optimized for readability)
            label = f"#{object_count}: {int(area)}"
            cv2.putText(result_img, label, (x, max(y - 10, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1, cv2.LINE_AA)
            
            objects_data.append({
                "Object ID": object_count,
                "Area (px²)": int(area),
                "Bounding Box (X)": x,
                "Bounding Box (Y)": y,
                "Width": w,
                "Height": h
            })

    return result_img, thresh, objects_data

# Helper function to convert PIL Image or Array to downloadable bytes
def convert_image_to_bytes(img_array):
    pil_img = Image.fromarray(img_array)
    buf = BytesIO()
    pil_img.save(buf, format="PNG")
    return buf.getvalue()

if uploaded_file is not None:
    # Read the image
    image = Image.open(uploaded_file)
    img_array = np.array(image)

    # Run processing
    processed_img, threshold_img, objects_list = process_image(
        img_array, 
        threshold_method, 
        manual_thresh_val, 
        min_area, 
        max_area
    )

    # UI Layout: Display metrics
    st.markdown("### Metrics Summary")
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    
    total_objects = len(objects_list)
    areas = [obj["Area (px²)"] for obj in objects_list]
    
    avg_area = int(np.mean(areas)) if areas else 0
    max_area_val = max(areas) if areas else 0
    min_area_val = min(areas) if areas else 0

    with col_m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Objects Detected</div>
            <div class="metric-value">{total_objects}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Average Area</div>
            <div class="metric-value">{avg_area} px²</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Largest Area</div>
            <div class="metric-value">{max_area_val} px²</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Smallest Area</div>
            <div class="metric-value">{min_area_val} px²</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("") # Spacing

    # Image Visualization Column Layout
    st.markdown("### Visualization")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Original Image")
        st.image(image, use_container_width=True)

    with col2:
        st.subheader("Processed Image (Contours & Bounding Boxes)")
        st.image(processed_img, use_container_width=True)

        # Download button for processed image
        btn_bytes = convert_image_to_bytes(processed_img)
        st.download_button(
            label=" Download Processed Image",
            data=btn_bytes,
            file_name="processed_image.png",
            mime="image/png"
        )

    # Detailed Data Table
    st.markdown("---")
    st.markdown("### Detected Objects Details")
    
    if objects_list:
        df = pd.DataFrame(objects_list)
        st.dataframe(df, use_container_width=True)
        
        # Download button for CSV
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=" Export Details to CSV",
            data=csv,
            file_name="detected_objects.csv",
            mime="text/csv"
        )
    else:
        st.info("No objects detected within the specified area ranges. Try adjusting the thresholds or filters.")

    # Threshold Debug View inside Expander
    st.write("")
    with st.expander(" View Threshold Image (Debug Window)"):
        st.image(threshold_img, caption="Binary Threshold Image", use_container_width=True)
        st.caption("White regions represent detected foreground objects.")

else:
    # Welcome / Upload instructions block when no image is uploaded
    st.info(" Please upload an image using the sidebar file uploader to begin.")
    
    # Beautiful placeholder UI card
    st.markdown("""
    <div style="background-color: white; border-radius: 8px; padding: 2.5rem; text-align: center; border: 2px dashed #ccc; margin-top: 2rem;">
        <span style="font-size: 4rem;"></span>
        <h3 style="margin-top: 1rem; color: #444;">No Image Loaded</h3>
        <p style="color: #666; max-width: 500px; margin: 0 auto;">
            Use the sidebar controls on the left to upload a photo of objects. The algorithm will automatically segments shapes and overlays area measurements.
        </p>
    </div>
    """, unsafe_allow_html=True)