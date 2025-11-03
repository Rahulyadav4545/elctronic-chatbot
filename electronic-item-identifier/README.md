# Electronic Item Identifier Chatbot

A web-based chatbot that identifies electronic items from text descriptions or images using NLTK for text processing and CLIP for multi-modal matching.

## Architecture

```
└── electronic-item-identifier/
    ├── app.py                # Flask backend
    ├── requirements.txt       # Python dependencies
    ├── catalog.json          # Sample product catalog
    ├── embeddings_cache.pkl  # Cached embeddings
    ├── static/
    │   ├── css/
    │   │   └── style.css     # Custom styles
    │   └── js/
    │       └── script.js     # Frontend logic
    ├── templates/
    │   └── index.html        # Chat UI
    ├── utils/
    │   ├── __init__.py
    │   ├── embeddings.py     # CLIP model and embedding logic
    │   └── preprocess.py     # Text preprocessing with NLTK
    └── tests/
        ├── __init__.py
        ├── test_preprocessing.py
        └── test_similarity.py
```

## Setup and Installation

1.  **Navigate to the project directory:**
    ```bash
    cd c:\Users\rahu\OneDrive\Desktop\electonicchatbot\electronic-item-identifier
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Download NLTK data:**
    ```bash
    python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
    ```

5.  **Run the application:**
    The CLIP model weights will be downloaded automatically on the first run.
    ```bash
    python app.py
    ```

6.  Open `http://localhost:5000` in your browser.

## API Endpoints

-   `POST /api/identify_text` - Identify item from text description.
-   `POST /api/identify_image` - Identify item from an uploaded image.
-   `POST /api/add_item` - Add a new item to the catalog.
-   `POST /api/refresh_embeddings` - Manually refresh the embeddings cache.

## Testing

To run the unit tests, execute the following command from the project root directory:

```bash
pytest
```

## How to Grade (Acceptance Criteria)

1.  **Text Description Matching**: From a description like “silver thin laptop 15 inch with HDMI”, the system returns the correct laptop name among the top-3 results with a confidence score >= 0.35.
2.  **Image Matching**: From a clean product image (e.g., one from the catalog), the top-1 returned product must match with a confidence score >= 0.5.
3.  **Graceful Fallback**: When a user uploads a poor or unknown image, the system gracefully replies with a message like "I am not confident..."
4.  **Add-Item API**: The `/api/add_item` endpoint successfully adds a new item to `catalog.json`, and subsequent queries can match it without restarting the server.
5.  **Unit Tests Pass**: All unit tests pass when running `pytest`.
