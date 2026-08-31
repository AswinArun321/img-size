# Image Size Analyzer

A simple computer vision application that detects objects in an image, calculates their area, and displays the results using an interactive Streamlit interface.

## Features

- Upload an image
- Detect objects using contours
- Calculate object area
- Set minimum and maximum area
- Choose Otsu or manual thresholding
- Display detected objects with bounding boxes
- View object statistics
- Download processed images
- Export object data as CSV

## Technologies Used

- Python
- Streamlit
- OpenCV
- NumPy
- Pillow
- Pandas

## Project Structure

```text
img-size-master/
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd img-size-master
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the URL shown in the terminal, usually:

```text
http://localhost:8501
```

## How It Works

```text
Upload Image
     ↓
Image Preprocessing
     ↓
Thresholding
     ↓
Contour Detection
     ↓
Area Filtering
     ↓
Object Measurement
     ↓
Display Results
```

## Output

The application displays:

- Original image
- Processed image
- Detected objects
- Object area
- Bounding boxes
- Object count
- Average area
- Largest and smallest object

You can also download the processed image and object data as a CSV file.

## Future Enhancements

- Real-world size measurement using calibration
- Object shape detection
- Better image segmentation
- Noise removal and morphological processing
- Object classification
- Database support
- Graphs and detailed reports
- Support for multiple images

## License

This project is for educational and learning purposes.