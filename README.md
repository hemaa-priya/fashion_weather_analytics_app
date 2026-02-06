# Fashion x Weather Assistant

A conversational AI assistant that analyzes the relationship between fashion sales and weather conditions. Built with Streamlit and powered by Databricks Model Serving (AgentBricks + Genie).

## Features

- **Interactive Chat Interface**: Natural language queries about fashion items and weather-based sales patterns
- **Smart Data Visualization**: Automatic table rendering for structured data responses
- **Image Display**: Product images rendered inline from model responses
- **Professional UI**: Dark theme with modern, clean design
- **Databricks Integration**: Connects to Databricks Model Serving endpoints

## Demo

Ask questions like:
- "What are the top-selling items during rainy weather?"
- "Show me rain-friendly products"
- "Which fashion items sell best in sunny conditions?"

## Prerequisites

- Python 3.10+
- Databricks workspace with Model Serving endpoint
- Valid Databricks Personal Access Token

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/fashion-weather-assistant.git
cd fashion-weather-assistant
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (optional)

```bash
export DATABRICKS_TOKEN="your-databricks-token"
export DATABRICKS_BASE_URL="https://your-workspace.cloud.databricks.com/serving-endpoints"
```

## Running Locally

```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`

## Deploying to Databricks Apps

### 1. Prepare your files

Ensure you have these files ready:
- `app.py` - Main application
- `app.yaml` - Databricks Apps configuration
- `requirements.txt` - Python dependencies

### 2. Deploy via Databricks UI

1. Navigate to your Databricks workspace
2. Go to **Compute** > **Apps**
3. Click **Create App**
4. Enter an app name (e.g., `fashion-weather-assistant`)
5. Upload `app.py`, `app.yaml`, and `requirements.txt`
6. Click **Deploy**

### 3. Deploy via Databricks CLI (Alternative)

```bash
# Configure CLI with correct profile
export DATABRICKS_CONFIG_PROFILE=your-profile

# Create and deploy
databricks apps create fashion-weather-assistant
databricks apps deploy fashion-weather-assistant --source-code-path .
```

## Project Structure

```
fashion-weather-assistant/
├── app.py              # Main Streamlit application
├── app.yaml            # Databricks Apps configuration
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── .gitignore          # Git ignore rules
```

## Configuration

### app.yaml

The `app.yaml` file configures the Databricks Apps deployment:

```yaml
command:
  - streamlit
  - run
  - app.py
  - --server.port
  - "8000"
  - --server.address
  - "0.0.0.0"
  - --server.headless
  - "true"

env:
  - name: DATABRICKS_TOKEN
    value: "your-token"  # Or use secrets: valueFrom: "{{secrets/scope/key}}"
  - name: DATABRICKS_BASE_URL
    value: "https://your-workspace.cloud.databricks.com/serving-endpoints"
```

### Using Secrets (Recommended for Production)

For production deployments, use Databricks Secrets instead of hardcoding tokens:

```yaml
env:
  - name: DATABRICKS_TOKEN
    valueFrom: "{{secrets/your-scope/databricks-token}}"
```

Create the secret:
```bash
databricks secrets create-scope your-scope
databricks secrets put-secret your-scope databricks-token --string-value "your-token"
```

## Tech Stack

- **Frontend**: Streamlit
- **AI/ML**: Databricks Model Serving (AgentBricks + Genie)
- **API Client**: OpenAI Python SDK (compatible with Databricks endpoints)
- **Data Processing**: Pandas

## License

MIT License - feel free to use this project for your own purposes.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Acknowledgments

- Powered by Databricks AgentBricks and Genie
- Built with Streamlit
