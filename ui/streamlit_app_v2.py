import streamlit as st
import requests
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="URL Shortener",
    page_icon="🔗",
    layout="wide"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

st.title("🔗 URL Shortener")
st.markdown("Transform your long URLs into short, shareable links")

# Initialize session state
if 'created_urls' not in st.session_state:
    st.session_state.created_urls = []

# Create tabs
tab1, tab2, tab3 = st.tabs(["✂️ Shorten URL", "📊 Statistics", "🔗 Redirect Test"])

# Tab 1: Shorten URL
with tab1:
    st.header("Create a Short URL")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        long_url = st.text_input("Enter your long URL", placeholder="https://www.example.com")
    with col2:
        custom_alias = st.text_input("Custom Alias (optional)", placeholder="my-link")
    
    expires_in_days = st.slider("Expire after (days)", 0, 365, 0, help="0 means never expires")
    
    if st.button("🚀 Shorten URL", type="primary", use_container_width=True):
        if not long_url:
            st.error("❌ Please enter a URL")
        else:
            try:
                data = {"url": long_url}
                if custom_alias:
                    data["custom_alias"] = custom_alias
                if expires_in_days > 0:
                    data["expires_in_days"] = expires_in_days
                
                with st.spinner("Creating short URL..."):
                    response = requests.post(
                        f"{API_BASE_URL}/shorten",
                        json=data,
                        timeout=10
                    )
                
                if response.status_code == 201:
                    result = response.json()
                    st.session_state.created_urls.append(result)
                    
                    st.success("✅ URL Shortened Successfully!")
                    
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.markdown(f"**Short URL:** `{result['short_url']}`")
                        st.markdown(f"**Short Code:** `{result['short_code']}`")
                        st.markdown(f"**Original URL:** `{result['original_url']}`")
                        
                        if result.get('expires_at'):
                            expires = datetime.fromisoformat(result['expires_at'].replace('Z', '+00:00'))
                            st.markdown(f"**Expires:** {expires.strftime('%Y-%m-%d %H:%M')}")
                        else:
                            st.markdown("**Expires:** Never")
                    
                    with col2:
                        st.code(result['short_url'])
                        st.markdown(f"[🔗 Open URL]({result['short_url']})")
                        
                        # QR Code
                        import urllib.parse
                        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={urllib.parse.quote(result['short_url'])}"
                        st.image(qr_url, width=150)
                
                elif response.status_code == 400:
                    error_data = response.json()
                    st.error(f"❌ {error_data.get('detail', 'Bad request')}")
                else:
                    st.error(f"❌ Error {response.status_code}: {response.text}")
            
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API. Make sure Docker is running with: docker-compose up -d")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Tab 2: Statistics
with tab2:
    st.header("URL Statistics")
    
    stats_input = st.text_input(
        "Enter short code or full URL",
        placeholder="abc123 or http://localhost:8000/abc123"
    )
    
    # Extract short code
    if stats_input:
        if stats_input.startswith("http://") or stats_input.startswith("https://"):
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
                    
                    # Display metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Clicks", stats.get('clicks', 0))
                    with col2:
                        if stats.get('created_at'):
                            try:
                                created = datetime.fromisoformat(stats['created_at'].replace('Z', '+00:00'))
                                st.metric("Created", created.strftime('%Y-%m-%d'))
                            except:
                                st.metric("Created", "N/A")
                        else:
                            st.metric("Created", "N/A")
                    with col3:
                        if stats.get('expires_at'):
                            try:
                                expires = datetime.fromisoformat(stats['expires_at'].replace('Z', '+00:00'))
                                days_left = max(0, (expires - datetime.now(expires.tzinfo)).days)
                                st.metric("Days Left", days_left)
                            except:
                                st.metric("Days Left", "N/A")
                        else:
                            st.metric("Expiration", "Never")
                    
                    # Show details
                    st.markdown("---")
                    st.markdown(f"**Short Code:** `{stats['short_code']}`")
                    st.markdown(f"**Original URL:** `{stats['original_url']}`")
                    
                    if stats.get('last_clicked_at'):
                        try:
                            last_click = datetime.fromisoformat(stats['last_clicked_at'].replace('Z', '+00:00'))
                            st.markdown(f"**Last Clicked:** {last_click.strftime('%Y-%m-%d %H:%M:%S')}")
                        except:
                            st.markdown("**Last Clicked:** Unknown")
                    else:
                        st.markdown("**Last Clicked:** Never")
                
                elif response.status_code == 404:
                    st.error("❌ Short URL not found")
                else:
                    st.error(f"❌ Error {response.status_code}: {response.text}")
            
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Tab 3: Redirect Test
with tab3:
    st.header("Test Redirect")
    
    test_code = st.text_input("Enter short code to test", placeholder="abc123")
    
    if st.button("🧪 Test Redirect", type="primary"):
        if not test_code:
            st.error("❌ Please enter a short code")
        else:
            try:
                response = requests.get(
                    f"{API_BASE_URL}/{test_code}",
                    allow_redirects=False,
                    timeout=10
                )
                
                if response.status_code == 307:
                    redirect_url = response.headers.get('location', 'Unknown')
                    st.success(f"✅ Redirect working!")
                    st.markdown(f"**Redirects to:** `{redirect_url}`")
                    st.markdown(f"[🔗 Test in Browser]({API_BASE_URL}/{test_code})")
                elif response.status_code == 404:
                    st.error("❌ Short URL not found or expired")
                else:
                    st.warning(f"⚠️ Unexpected status: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Sidebar - Recent URLs
st.sidebar.markdown("### Recent URLs")
if st.session_state.created_urls:
    for url in reversed(st.session_state.created_urls[-5:]):
        st.sidebar.markdown(f"🔗 [{url['short_code']}]({url['short_url']})")
else:
    st.sidebar.info("No URLs created yet")

# API Status in sidebar
try:
    health = requests.get(f"{API_BASE_URL}/health/health", timeout=2)
    if health.status_code == 200:
        st.sidebar.success("✅ API Online")
    else:
        st.sidebar.error("❌ API Error")
except:
    st.sidebar.error("❌ API Offline")
    st.sidebar.info("Run: docker-compose up -d")
