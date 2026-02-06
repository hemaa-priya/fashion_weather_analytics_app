import streamlit as st
from openai import OpenAI
import re
import os
import pandas as pd
from io import StringIO

# Page configuration
st.set_page_config(
    page_title="Fashion x Weather Assistant",
    page_icon=None,
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Main container styling */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }

    /* Header styling */
    .main-header {
        font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 2.2rem;
        font-weight: 600;
        color: #e8e8e8;
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 1rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        letter-spacing: -0.02em;
    }

    .sub-header {
        font-family: 'SF Pro Text', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 0.95rem;
        color: #8b8b9e;
        text-align: center;
        margin-top: -0.5rem;
        margin-bottom: 2rem;
    }

    /* Chat message containers */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        backdrop-filter: blur(10px);
    }

    /* User message styling */
    [data-testid="stChatMessageContent"] {
        font-family: 'SF Pro Text', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 0.95rem;
        line-height: 1.6;
        color: #e0e0e0;
    }

    /* Input styling */
    .stChatInput {
        border-radius: 12px;
    }

    .stChatInput > div {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
    }

    .stChatInput input {
        color: #e8e8e8;
        font-family: 'SF Pro Text', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stChatInput input::placeholder {
        color: #6b6b7b;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(15, 15, 25, 0.95);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Image container styling */
    .image-container {
        background: rgba(255, 255, 255, 0.02);
        border-radius: 8px;
        padding: 0.5rem;
        margin: 0.75rem 0;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Spinner styling */
    .stSpinner > div {
        border-color: #4a9eff transparent transparent transparent;
    }

    /* Hide Streamlit branding but keep sidebar toggle */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Style the sidebar toggle button */
    [data-testid="collapsedControl"] {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 8px;
    }

    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.02);
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 3px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.2);
    }

    /* Response text styling */
    .response-text {
        font-family: 'SF Pro Text', -apple-system, BlinkMacSystemFont, sans-serif;
        line-height: 1.7;
        color: #d8d8e8;
    }

    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #4a9eff 0%, #3d7dd8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-family: 'SF Pro Text', -apple-system, BlinkMacSystemFont, sans-serif;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #5aa8ff 0%, #4a8ae8 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(74, 158, 255, 0.3);
    }

    /* Table styling */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 8px;
        overflow: hidden;
    }

    .stDataFrame table {
        color: #e0e0e0 !important;
    }

    .stDataFrame th {
        background: rgba(74, 158, 255, 0.2) !important;
        color: #e8e8e8 !important;
        font-weight: 600 !important;
    }

    .stDataFrame td {
        background: rgba(255, 255, 255, 0.02) !important;
        color: #d0d0d0 !important;
    }

    /* Product card styling */
    .product-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .product-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    }

    .product-name {
        font-size: 1.1rem;
        font-weight: 600;
        color: #e8e8e8;
        margin-bottom: 0.5rem;
    }

    .product-details {
        font-size: 0.9rem;
        color: #a0a0b0;
        margin-bottom: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)


def get_databricks_client():
    """Initialize and return the OpenAI client configured for Databricks."""
    databricks_token = os.environ.get("DATABRICKS_TOKEN")
    if not databricks_token:
        st.error("DATABRICKS_TOKEN environment variable is not set. Please set it before running the app.")
        st.stop()
    base_url = os.environ.get("DATABRICKS_BASE_URL", "https://e2-demo-field-eng.cloud.databricks.com/serving-endpoints")

    return OpenAI(
        api_key=databricks_token,
        base_url=base_url
    )


def parse_markdown_table(table_text):
    """
    Parse a markdown table and return a pandas DataFrame.
    """
    lines = [line.strip() for line in table_text.strip().split('\n') if line.strip()]

    if len(lines) < 2:
        return None

    # Parse header
    header_line = lines[0]
    headers = [cell.strip() for cell in header_line.split('|') if cell.strip()]

    # Skip the separator line (line with dashes)
    data_lines = []
    for line in lines[1:]:
        # Skip separator lines
        if re.match(r'^[\s|:\-]+$', line):
            continue
        cells = [cell.strip() for cell in line.split('|') if cell.strip() or line.count('|') > 1]
        # Filter out empty strings but keep actual empty cells
        cells = [cell.strip() for cell in line.split('|')][1:-1] if line.startswith('|') else [cell.strip() for cell in line.split('|')]
        cells = [c.strip() for c in cells if c.strip() != '']
        if cells and len(cells) >= len(headers) - 1:
            data_lines.append(cells[:len(headers)])

    if not data_lines:
        return None

    try:
        df = pd.DataFrame(data_lines, columns=headers[:len(data_lines[0])] if len(headers) >= len(data_lines[0]) else headers + [f'col_{i}' for i in range(len(data_lines[0]) - len(headers))])
        return df
    except Exception:
        return None


def extract_tables_and_text(text):
    """
    Extract markdown tables from text and return them separately.
    Returns: (text_parts, tables) where text_parts is a list of text segments
    and tables is a list of DataFrames.
    """
    # Pattern to match markdown tables (lines starting and ending with |)
    table_pattern = r'(\|[^\n]+\|\n(?:\|[-:\s|]+\|\n)?(?:\|[^\n]+\|\n?)+)'

    tables = []
    parts = []
    last_end = 0

    for match in re.finditer(table_pattern, text):
        # Add text before the table
        if match.start() > last_end:
            parts.append(('text', text[last_end:match.start()].strip()))

        # Parse the table
        table_text = match.group(1)
        df = parse_markdown_table(table_text)
        if df is not None:
            parts.append(('table', df))
            tables.append(df)
        else:
            # If parsing failed, treat as text
            parts.append(('text', table_text))

        last_end = match.end()

    # Add remaining text
    if last_end < len(text):
        remaining = text[last_end:].strip()
        if remaining:
            parts.append(('text', remaining))

    return parts


def extract_image_urls(text):
    """
    Extract image URLs from text.
    Returns the text with URLs processed and a list of image URLs.
    """
    image_pattern = r'(https?://[^\s<>"{}|\\\^`\[\]()]+\.(?:jpg|jpeg|png|gif|webp|bmp|svg)(?:\?[^\s<>"{}|\\\^`\[\]()]*)?)'

    # Also match githubusercontent URLs (common for GitHub hosted images)
    github_pattern = r'(https?://raw\.githubusercontent\.com/[^\s<>"{}|\\\^`\[\]()]+)'

    image_urls = []

    # Find explicit image URLs
    explicit_images = re.findall(image_pattern, text, re.IGNORECASE)
    image_urls.extend(explicit_images)

    # Find GitHub raw URLs
    github_images = re.findall(github_pattern, text, re.IGNORECASE)
    for url in github_images:
        if url not in image_urls:
            image_urls.append(url)

    return list(set(image_urls))


def clean_agent_tags(text):
    """
    Remove agent/tool name tags and clean markdown formatting from the response text.
    """
    # Remove <name>...</name> tags
    cleaned = re.sub(r'<name>[^<]*</name>', '', text)
    # Remove any other common metadata tags
    cleaned = re.sub(r'<tool>[^<]*</tool>', '', cleaned)
    cleaned = re.sub(r'<agent>[^<]*</agent>', '', cleaned)

    # Remove ALL markdown heading markers (# ## ### #### etc.)
    cleaned = re.sub(r'^#{1,6}\s+', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'\s#{1,6}\s+', ' ', cleaned)
    cleaned = re.sub(r'#{2,}', '', cleaned)

    # Clean up broken image markdown syntax like ![Name] or ![
    cleaned = re.sub(r'!\[[^\]]*\]\s*', '', cleaned)
    cleaned = re.sub(r'!\[', '', cleaned)

    # Clean up extra whitespace
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
    cleaned = re.sub(r'  +', ' ', cleaned)

    return cleaned


def escape_markdown_chars(text):
    """
    Escape special markdown/LaTeX characters to prevent formatting issues.
    """
    # Escape backslashes first
    text = text.replace('\\', '\\\\')
    # Escape dollar signs (LaTeX math)
    text = text.replace('$', '&#36;')
    # Escape asterisks (markdown bold/italic)
    text = text.replace('*', '&#42;')
    # Escape underscores (markdown italic)
    text = text.replace('_', '&#95;')
    return text


def extract_and_render_content(text):
    """
    Extract image URLs from text and render them as images.
    Returns the text with URLs removed and a list of image URLs.
    """
    # First, clean agent tags
    text = clean_agent_tags(text)

    image_urls = extract_image_urls(text)

    # Remove image URLs from text for cleaner display
    cleaned_text = text
    for url in image_urls:
        cleaned_text = cleaned_text.replace(url, '')

    # Clean up any leftover whitespace or empty parentheses/brackets
    cleaned_text = re.sub(r'\(\s*\)', '', cleaned_text)
    cleaned_text = re.sub(r'\[\s*\]', '', cleaned_text)
    cleaned_text = re.sub(r'\[View Image\]', '', cleaned_text)
    cleaned_text = re.sub(r'\s{2,}', ' ', cleaned_text)
    cleaned_text = cleaned_text.strip()

    return cleaned_text, image_urls


def query_model(client, user_message, model_name="mas-9f287432-endpoint"):
    """Send a query to the model and return the response."""
    try:
        response = client.responses.create(
            model=model_name,
            input=[
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )

        # Extract the response text
        response_text = " ".join(
            getattr(content, "text", "")
            for output in response.output
            for content in getattr(output, "content", [])
        )

        return response_text

    except Exception as e:
        return f"Error communicating with the model: {str(e)}"


def render_image_with_html(url, caption=None):
    """
    Render image using HTML img tag - works better in Databricks Apps.
    The browser fetches the image directly, bypassing server restrictions.
    """
    caption_html = f'<p style="text-align:center;color:#a0a0b0;font-size:0.85rem;margin-top:4px;">{caption}</p>' if caption else ''
    img_html = f'''
    <div style="background:rgba(255,255,255,0.03);border-radius:8px;padding:8px;margin-bottom:10px;">
        <img src="{url}" style="width:100%;border-radius:6px;display:block;" alt="{caption or 'Product image'}"/>
        {caption_html}
    </div>
    '''
    st.markdown(img_html, unsafe_allow_html=True)


def render_table_with_images(df):
    """
    Render a DataFrame, extracting and displaying images from URL columns.
    """
    # Check if there's an image_url column
    image_col = None
    for col in df.columns:
        if 'image' in col.lower() or 'url' in col.lower() or 'img' in col.lower():
            image_col = col
            break

    if image_col and image_col in df.columns:
        # Display as product cards with images
        image_urls = df[image_col].tolist()

        # Create a display DataFrame without the image URL column
        display_df = df.drop(columns=[image_col], errors='ignore')

        # Display the table
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Get item names if available
        name_col = None
        for col in display_df.columns:
            if 'name' in col.lower() or 'item' in col.lower():
                name_col = col
                break

        # Display images in a grid using HTML
        st.markdown("**Product Images:**")
        cols = st.columns(min(len(image_urls), 4))
        for idx, url in enumerate(image_urls):
            if url and isinstance(url, str) and url.startswith('http'):
                with cols[idx % 4]:
                    caption = display_df.iloc[idx][name_col] if name_col and idx < len(display_df) else None
                    render_image_with_html(url, caption)
    else:
        # Just display the table
        st.dataframe(df, use_container_width=True, hide_index=True)


def render_message_with_images(message_content):
    """Render a message, displaying tables and images properly."""
    # First, clean any agent tags from the content
    message_content = clean_agent_tags(message_content)

    # Extract and process tables
    parts = extract_tables_and_text(message_content)

    all_image_urls = []

    for part_type, content in parts:
        if part_type == 'table':
            render_table_with_images(content)
        else:
            # Process text content
            cleaned_text, image_urls = extract_and_render_content(content)
            all_image_urls.extend(image_urls)

            if cleaned_text:
                # Escape special characters to prevent LaTeX/markdown rendering issues
                safe_text = escape_markdown_chars(cleaned_text)
                st.markdown(safe_text, unsafe_allow_html=True)

    # Display any standalone images that weren't in tables
    if all_image_urls:
        # Remove duplicates
        unique_urls = list(dict.fromkeys(all_image_urls))

        st.markdown("**Images:**")
        cols = st.columns(min(len(unique_urls), 3))
        for idx, url in enumerate(unique_urls):
            with cols[idx % 3]:
                render_image_with_html(url)


def main():
    # Header
    st.markdown('<div class="main-header">Fashion x Weather Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Powered by AgentBricks x Genie</div>', unsafe_allow_html=True)

    # Initialize session state for chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "client" not in st.session_state:
        st.session_state.client = get_databricks_client()

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_message_with_images(message["content"])
            else:
                st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = query_model(st.session_state.client, prompt)

            render_message_with_images(response)

            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})

    # Sidebar with controls
    with st.sidebar:
        st.markdown("### Settings")

        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.markdown("---")
        st.markdown("### About")
        st.markdown(
            "This assistant is powered by a AgentBricks x Genie. "
            "Ask questions about items, products, or any information available in the system."
        )


if __name__ == "__main__":
    main()
