import streamlit as st
import requests
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="URL Shortener",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    .result-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .stats-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 8px;
        margin-top: 10px;
    }
    .error-box {
        background-color: #ffebee;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #f44336;
    }
    .success-box {
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

# Initialize session state
if 'shortened_urls' not in st.session_state:
    st.session_state.shortened_urls = []

# Sidebar
with st.sidebar:
    st.markdown("### 🔗 URL Shortener")
    st.markdown("---")
    
    # API Status Check
    st.markdown("#### API Status")
    try:
        response = requests.get(f"{API_BASE_URL}/health/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'healthy':
                st.success("✅ API is Online")
                st.markdown(f"**MongoDB:** {data['services'].get('mongodb', 'Unknown')}")
                st.markdown(f"**Redis:** {data['services'].get('redis', 'Unknown')}")
            else:
                st.error("⚠️ API has issues")
        else:
            st.error("❌ API is Offline")
    except:
        st.error("❌ Cannot connect to API")
        st.info("Make sure to run: docker-compose up -d")
    
    st.markdown("---")
    st.markdown("#### Quick Links")
    st.markdown("- [API Documentation](http://localhost:8000/docs)")
    st.markdown("- [Health Check](http://localhost:8000/health/health)")
    
    st.markdown("---")
    st.markdown("#### Recent URLs")
    if st.session_state.shortened_urls:
        for url_data in st.session_state.shortened_urls[-5:]:
            st.markdown(f"🔗 [{url_data['short_code']}]({url_data['short_url']})")

# Main content
st.markdown('<h1 class="main-header">🔗 URL Shortener</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Transform your long URLs into short, shareable links</p>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3 = st.tabs(["✂️ Shorten URL", "📊 Statistics", "🔗 Redirect Test"])

# Tab 1: Shorten URL
with tab1:
    st.markdown("### Create a Short URL")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        long_url = st.text_input(
            "Enter your long URL",
            placeholder="https://www.example.com/very/long/url/path",
            help="Paste the URL you want to shorten"
        )
    
    with col2:
        custom_alias = st.text_input(
            "Custom Alias (Optional)",
            placeholder="my-link",
            help="Create a custom short code (4-16 characters, letters, numbers, -, _)"
        )
    
    expires_in_days = st.slider(
        "Expire after (days)",
        min_value=0,
        max_value=365,
        value=0,
        help="0 means never expires"
    )
    
    if st.button("🚀 Shorten URL", type="primary", use_container_width=True):
        if not long_url:
            st.error("❌ Please enter a URL")
        else:
            try:
                # Prepare request data
                data = {"url": long_url}
                if custom_alias:
                    data["custom_alias"] = custom_alias
                if expires_in_days > 0:
                    data["expires_in_days"] = expires_in_days
                
                # Make API request
                with st.spinner("Creating short URL..."):
                    response = requests.post(
                        f"{API_BASE_URL}/shorten",
                        json=data,
                        timeout=10
                    )
                
                if response.status_code == 201:
                    result = response.json()
                    
                    # Save to session
                    st.session_state.shortened_urls.append(result)
                    
                    # Display result
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.markdown("#### ✅ URL Shortened Successfully!")
                    
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**Short URL:** `{result['short_url']}`")
                        st.markdown(f"**Short Code:** `{result['short_code']}`")
                        st.markdown(f"**Original URL:** `{result['original_url']}`")
                        
                        if result.get('expires_at'):
                            expires = datetime.fromisoformat(result['expires_at'].replace('Z', '+00:00'))
                            st.markdown(f"**Expires:** {expires.strftime('%Y-%m-%d %H:%M:%S')}")
                        else:
                            st.markdown("**Expires:** Never")
                    
                    with col2:
                        st.markdown("&nbsp;")
                        if st.button("📋 Copy URL", key="copy_btn"):
                            st.code(result['short_url'])
                            st.success("URL copied to clipboard!")
                        
                        st.markdown(f"[🔗 Open URL]({result['short_url']})")
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Show QR Code option
                    st.markdown("&nbsp;")
                    qr_col1, qr_col2 = st.columns([1, 3])
                    with qr_col1:
                        import urllib.parse
                        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={urllib.parse.quote(result['short_url'])}"
                        st.image(qr_url, caption="QR Code", width=150)
                    with qr_col2:
                        st.markdown("#### 📱 QR Code")
                        st.markdown("Scan this QR code with your phone to access the shortened URL instantly.")
                
                elif response.status_code == 400:
                    error_data = response.json()
                    st.markdown('<div class="error-box">', unsafe_allow_html=True)
                    st.error(f"❌ {error_data.get('detail', 'Bad Request')}")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                else:
                    st.error(f"❌ Error: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.markdown('<div class="error-box">', unsafe_allow_html=True)
                st.error("❌ Cannot connect to API")
                st.info("Make sure Docker is running and services are started with: docker-compose up -d")
                st.markdown('</div>', unsafe_allow_html=True)
            
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Tab 2: Statistics
with tab2:
    st.markdown("### 📊 URL Statistics")
    
    stats_input = st.text_input(
        "Enter short code or full URL",
        placeholder="abc123 or http://localhost:8000/abc123",
        help="Enter the short code or paste the full short URL"
    )
    
    # Extract short code from full URL if needed
    if stats_input:
        if stats_input.startswith("http://") or stats_input.startswith("https://"):
            # Extract short code from URL
            stats_code = stats_input.rstrip("/").split("/")[-1]
        else:
            stats_code = stats_input.strip()
    else:
        stats_code = ""
    
    if st.button("📈 Get Statistics", type="primary"):
        if not stats_code:
            st.error("❌ Please enter a short code")
        else:
            try:
                with st.spinner("Fetching statistics..."):
                    response = requests.get(
                        f"{API_BASE_URL}/stats/{stats_code}",
                        timeout=10
                    )
                
                if response.status_code == 200:
                    stats = response.json()
                    
                    st.markdown('<div class="stats-box">', unsafe_allow_html=True)
                    
                    # Create metric cards
                    metric_col1, metric_col2, metric_col3 = st.columns(3)
                    
                    with metric_col1:
                        st.metric(
                            label="Total Clicks",
                            value=stats.get('clicks', 0)
                        )
                    
                    with metric_col2:
                        created_at = datetime.fromisoformat(stats['created_at'].replace('Z', '+00:00'))
                        st.metric(
                            label="Created",
                            value=created_at.strftime('%Y-%m-%d')
                        )
                    
                    with metric_col3:
                        if stats.get('expires_at'):
                            expires_at = datetime.fromisoformat(stats['expires_at'].replace('Z', '+00:00'))
                            days_left = (expires_at - datetime.now(expires_at.tzinfo)).days
                            st.metric(
                                label="Days Left",
                                value=max(0, days_left)
                            )
                        else:
                            st.metric(
                                label="Expiration",
                                value="Never"
                            )
                    
                    st.markdown("---")
                    
                    # Detailed info
                    st.markdown(f"**Short Code:** `{stats['short_code']}`")
                    st.markdown(f"**Original URL:** `{stats['original_url']}`")
                    
                    if stats.get('last_clicked_at'):
                        last_click = datetime.fromisoformat(stats['last_clicked_at'].replace('Z', '+00:00'))
                        st.markdown(f"**Last Clicked:** {last_click.strftime('%Y-%m-%d %H:%M:%S')}")
                    else:
                        st.markdown("**Last Clicked:** Never")
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Visual chart
                    if stats.get('clicks', 0) > 0:
                        st.markdown("### 📊 Click Activity")
                        st.progress(min(stats.get('clicks', 0) / 100, 1.0))
                        st.caption(f"Click count: {stats.get('clicks', 0)}")
                
                elif response.status_code == 404:
                    st.markdown('<div class="error-box">', unsafe_allow_html=True)
                    st.error("❌ Short URL not found")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                else:
                    st.error(f"❌ Error: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.markdown('<div class="error-box">', unsafe_allow_html=True)
                st.error("❌ Cannot connect to API")
                st.info("Make sure the API is running")
                st.markdown('</div>', unsafe_allow_html=True)
            
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Tab 3: Redirect Test
with tab3:
    st.markdown("### 🔗 Test Redirect")
    
    test_code = st.text_input(
        "Enter short code to test redirect",
        placeholder="abc123",
        help="Test if the short URL redirects correctly"
    )
    
    if st.button("🧪 Test Redirect", type="primary"):
        if not test_code:
            st.error("❌ Please enter a short code")
        else:
            try:
                with st.spinner("Testing redirect..."):
                    response = requests.get(
                        f"{API_BASE_URL}/{test_code}",
                        allow_redirects=False,
                        timeout=10
                    )
                
                if response.status_code == 307:
                    redirect_url = response.headers.get('location', 'Unknown')
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.success("✅ Redirect working!")
                    st.markdown(f"**Redirects to:** `{redirect_url}`")
                    st.markdown(f"**Status Code:** {response.status_code}")
                    st.markdown(f"[🔗 Test in Browser]({API_BASE_URL}/{test_code})")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                elif response.status_code == 404:
                    st.markdown('<div class="error-box">', unsafe_allow_html=True)
                    st.error("❌ Short URL not found or expired")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                else:
                    st.warning(f"⚠️ Unexpected status code: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.markdown('<div class="error-box">', unsafe_allow_html=True)
                st.error("❌ Cannot connect to API")
                st.markdown('</div>', unsafe_allow_html=True)
            
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: #666;'>Built with ❤️ using FastAPI + MongoDB + Redis</p>", unsafe_allow_html=True)
