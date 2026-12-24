# 🐾 Animal Classification Using Deep Learning

A Deep Learning project that classifies animal images into three categories: **Chicken, Dog, and Horse** using two different Convolutional Neural Network architectures: a Custom CNN and VGG16 with Transfer Learning.

The project provides an interactive web application that allows users to upload animal images, select a classification model, and compare predictions and confidence scores.

---

## 🚀 Project Overview

This project explores and compares two deep learning approaches for image classification:

- **Custom CNN:** A convolutional neural network designed and trained from scratch.
- **VGG16:** A pretrained deep learning architecture adapted using Transfer Learning.

Both models are integrated into a web application that allows users to test predictions and compare model performance.

## ✨ Key Features

- Animal image classification across three categories.
- Custom CNN model trained from scratch.
- VGG16 Transfer Learning implementation.
- Compare predictions from both models.
- Select CNN-only or VGG16-only classification.
- Display predicted animal classes and confidence scores.
- Interactive Streamlit user interface.
- FastAPI backend for model inference.
- GPU acceleration support when available.

## 📊 Dataset

The dataset contains **10,584 images** distributed across three animal categories.

| Class | Description |
|---|---|
| Chicken | Chicken images |
| Dog | Dog images |
| Horse | Horse images |

Dataset structure:

```text
data/
├── chicken/
├── dog/
└── horse/
```

## 🧠 Models

### 1. Custom CNN

A convolutional neural network developed and trained from scratch to classify animal images.

Model weights: `cnn.pth`

### 2. VGG16 Transfer Learning

VGG16 is used as a pretrained feature extractor. Its final classification layer is replaced to support the three target animal classes.

Model weights: `vgg16.pth`

## 📈 Model Performance

According to the validation results recorded in the training notebook:

| Metric | VGG16 |
|---|---:|
| Training Accuracy | 97.9% |
| Validation Accuracy | 98.3% |
| Validation Loss | 0.034 |

The project also includes a comparison between the Custom CNN and VGG16.

*Note: Validation performance does not necessarily represent performance on unseen real-world images.*

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PyTorch | Deep Learning framework |
| Torchvision | Image transformations and pretrained models |
| CNN | Image feature extraction and classification |
| VGG16 | Transfer Learning |
| FastAPI | Backend API |
| Streamlit | Interactive web interface |
| Pillow | Image processing |
| NumPy | Numerical operations |
| Pandas | Data analysis |
| Matplotlib | Visualization |
| Scikit-learn | Model evaluation |

## 📁 Project Structure

```text
Animal-Classification/
│
├── data/
│   ├── chicken/
│   ├── dog/
│   └── horse/
│
├── app.py
├── ui.py
├── classes.json
│
├── cnn.pth
├── vgg16.pth
│
├── herd_background.png
│
├── Animal_Classification_Task_Reference_Style.ipynb
│
├── requirements.txt
├── .gitignore
└── .gitattributes
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/ka44-d/Animal-Classification-with-deeplearning-.git
```

```bash
cd Animal-Classification-with-deeplearning-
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

**Important:** Install the appropriate PyTorch and Torchvision versions for your system. For GPU acceleration, install a build compatible with your CUDA environment.

### 4. Run the FastAPI backend

```bash
uvicorn app:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Run the Streamlit application

Open another terminal in the project directory and run:

```bash
streamlit run ui.py
```

The application will open in your browser.

## 🖥️ Application Workflow

1. Open the Streamlit application.
2. Upload an animal image.
3. Select the desired classification mode:
   - Compare Both Models
   - CNN Only
   - VGG16 Only
4. Submit the image for prediction.
5. View the predicted animal class and confidence score.
6. Compare the results when both models are selected.

## 🔬 Experiments

The Jupyter Notebook includes:

- Dataset exploration and preprocessing.
- Image transformations.
- Custom CNN architecture.
- VGG16 Transfer Learning.
- Model training and validation.
- Loss and accuracy visualization.
- Model evaluation and comparison.
- Saving trained model weights.

## 👨‍💻 Author

**Kamal Ayman**

Computer Science & Artificial Intelligence Student  
IoT & Big Data Analysis

- GitHub: [@ka44-d](https://github.com/ka44-d)
- LinkedIn: [Kamal Ayman](https://www.linkedin.com/in/kamal-ayman-23ba763a8/)

---

⭐ If you find this project interesting, consider giving it a star!