# Twitter/X Indian Stock Market Scraper & Analysis

A comprehensive Python-based solution for scraping, processing, and analyzing Twitter/X data related to Indian stock market discussions. This project focuses on hashtags like #nifty50, #sensex, #intraday, and #banknifty to extract insights for algorithmic trading signals.

## 🚀 Features

- **Advanced Web Scraping**: Uses Playwright for robust Twitter/X data collection with anti-detection measures
- **Data Processing**: Concurrent processing with memory-efficient chunked operations
- **Text-to-Signal Conversion**: TF-IDF vectorization for quantitative analysis
- **Performance Optimized**: Scalable architecture handling 10x data volumes
- **No Paid APIs**: Completely free solution without requiring Twitter API keys

## 📊 Project Overview

### Data Collection
- Scrapes tweets containing Indian stock market hashtags (#nifty50, #sensex, #intraday, #banknifty)
- Collects 2000+ unique tweets with complete metadata
- Extracts: username, timestamp, content, engagement metrics, mentions, hashtags

### Data Processing
- Cleans and normalizes tweet data
- Removes duplicates and handles Unicode characters
- Stores data in efficient Parquet format
- Concurrent processing for large datasets

### Analysis & Insights
- Converts textual data to numerical vectors using TF-IDF
- Identifies key features and patterns in stock market discussions
- Memory-efficient visualization for large datasets
- Foundation for algorithmic trading signal generation

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Git
- Modern web browser (Chrome recommended)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd twitter-stock-scraper
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Mac/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**
   ```bash
   python -m playwright install
   ```

## 📁 Project Structure

```
twitter-stock-scraper/
├── twitter_scraper_v3.py      # Main scraper (most reliable version)
├── twitter_scraper_v2.py      # Alternative scraper with enhanced stealth
├── twitter_scraper.py         # Original scraper
├── data_processing.py         # Data cleaning and normalization
├── text_to_signal.py          # TF-IDF analysis and feature extraction
├── view_parquet.py           # Data visualization utility
├── requirements.txt           # Python dependencies
├── README.md                 # This file
├── sample_data/              # Sample output data
│   ├── tweets.csv            # Sample scraped tweets
│   ├── tweets_cleaned.parquet # Processed data
│   └── tfidf_top_features.png # Analysis visualization
└── docs/                     # Technical documentation
    └── technical_approach.md
```

## 🚀 Usage

### 1. Data Collection
```bash
python twitter_scraper_v3.py
```
- Opens browser window for manual login
- Follow prompts to authenticate with Twitter/X
- Automatically saves cookies for future sessions
- Collects 2000+ unique tweets (conservative approach)

### 2. Data Processing
```bash
python data_processing.py
```
- Cleans and normalizes collected data
- Removes duplicates and handles special characters
- Saves processed data in Parquet format

### 3. Text Analysis
```bash
python text_to_signal.py
```
- Performs TF-IDF vectorization
- Generates feature importance visualization
- Creates foundation for trading signals

### 4. View Results
```bash
python view_parquet.py
```
- Displays processed data statistics
- Shows sample of collected tweets

## 🔧 Configuration

### Scraper Settings
Edit `twitter_scraper_v3.py` to modify:
- `HASHTAGS`: Target hashtags for scraping
- `TWEET_LIMIT`: Number of tweets to collect
- `BATCH_SIZE`: Processing batch size for memory efficiency

### Performance Tuning
- Adjust `CHUNK_SIZE` in `data_processing.py` for memory optimization
- Modify `N_JOBS` in `text_to_signal.py` for parallel processing
- Change `max_features` in TF-IDF for different analysis granularity

## 📈 Sample Output

### Data Statistics
- **Total tweets collected**: 2000+
- **Unique usernames**: 1500+
- **Hashtags found**: 5000+
- **Processing time**: 30-60 minutes (conservative approach)

### Analysis Results
- Top TF-IDF features identified
- Feature importance visualization saved as PNG
- Quantitative vectors ready for trading signal generation

## 🛡️ Anti-Detection Features

### Stealth Measures
- Human-like scrolling behavior with random delays
- Realistic browser fingerprinting
- Cookie-based session management
- Conservative scraping limits
- Error detection and recovery

### Browser Settings
- Randomized user agents and viewport sizes
- Disabled automation indicators
- Stealth scripts to hide webdriver properties
- Realistic mouse movements and interactions

## 🔍 Technical Approach

### Data Collection Strategy
1. **Conservative Scraping**: Slow, human-like behavior to avoid detection
2. **Multiple Selectors**: Fallback strategies for robust data extraction
3. **Error Recovery**: Automatic handling of rate limits and blocks
4. **Session Management**: Cookie persistence for efficient re-authentication

### Processing Pipeline
1. **Chunked Processing**: Memory-efficient handling of large datasets
2. **Concurrent Operations**: Parallel processing for improved performance
3. **Deduplication**: Multi-level duplicate removal
4. **Unicode Handling**: Proper encoding for Indian language content

### Analysis Methodology
1. **TF-IDF Vectorization**: Converts text to numerical features
2. **Feature Selection**: Identifies most important terms and phrases
3. **Scalable Architecture**: Handles 10x data volumes efficiently
4. **Memory Optimization**: Streaming and batch processing techniques

## 📊 Performance Optimization

### Memory Efficiency
- Chunked data processing (10,000 rows per chunk)
- Streaming TF-IDF computation
- Efficient Parquet storage format
- Garbage collection optimization

### Scalability Features
- Concurrent processing with ThreadPoolExecutor
- Parallel TF-IDF with joblib
- Batch processing for large datasets
- Configurable chunk sizes for different hardware

### Processing Speed
- Optimized selectors for faster extraction
- Efficient deduplication algorithms
- Parallel feature extraction
- Memory-mapped file operations

## 🚨 Important Notes

### Legal & Ethical Considerations
- **Educational/Research Use Only**: This tool is for learning and research purposes
- **Respect Rate Limits**: Conservative scraping to avoid overwhelming servers
- **Terms of Service**: Ensure compliance with Twitter/X terms of service
- **Data Privacy**: Handle collected data responsibly

### Limitations
- Twitter/X actively blocks automated access
- Success rate depends on account status and IP reputation
- Requires manual login for authentication
- Processing time scales with data volume

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Playwright team for browser automation capabilities
- Scikit-learn for machine learning utilities
- Pandas and PyArrow for efficient data processing
- Twitter/X community for the data source

## 📞 Support

For questions, issues, or contributions:
- Open an issue on GitHub
- Check the technical documentation in `/docs`
- Review sample data in `/sample_data`

---

**Disclaimer**: This project is for educational and research purposes only. Users are responsible for complying with all applicable laws and terms of service.
